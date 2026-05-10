#!/usr/bin/env python3
"""Validate SKILL.md frontmatter against the schema in docs/SKILL_SCHEMA.md.

Usage:
    python tools/validate_skill.py <path1> [<path2> ...]

Exit codes:
    0 — every path passed
    1 — at least one path failed
    2 — bad CLI invocation (no paths given)

Stdlib-only by default. PyYAML is used opportunistically when present, but a
minimal flat-YAML parser handles the shapes seen in this repo's frontmatter so
the tool runs in any Python environment.
"""

from __future__ import annotations

import os
import re
import sys
from typing import Any

try:  # opportunistic PyYAML
    import yaml as _yaml  # type: ignore[import-untyped]

    _HAS_YAML = True
except ImportError:  # pragma: no cover - exercised only when PyYAML missing
    _HAS_YAML = False

NAME_RE = re.compile(r"^[a-z][a-z0-9-]{0,63}$")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+")
MIN_DESCRIPTION_LEN = 20


def _read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def _extract_frontmatter(text: str) -> tuple[str | None, int]:
    """Return (frontmatter_text, frontmatter_start_line) or (None, 1) if absent.

    `frontmatter_start_line` points at the line of the opening `---` (1-indexed)
    so caller can compute approximate line numbers for individual keys.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, 1
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            return "\n".join(lines[1:idx]), 1
    return None, 1


def _minimal_yaml_parse(text: str) -> dict[str, Any]:
    """Parse the narrow YAML subset used in SKILL.md frontmatter.

    Handles:
      key: scalar value
      key: [a, b, c]
      key:
        - item1
        - item2
    """
    data: dict[str, Any] = {}
    current_list_key: str | None = None
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if current_list_key is not None and line.lstrip().startswith("- "):
            item = line.lstrip()[2:].strip().strip("'\"")
            data.setdefault(current_list_key, []).append(item)
            continue
        current_list_key = None
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip()
        if not value:
            data[key] = []
            current_list_key = key
            continue
        if value.startswith("[") and value.endswith("]"):
            inner = value[1:-1].strip()
            data[key] = (
                [item.strip().strip("'\"") for item in inner.split(",") if item.strip()]
                if inner
                else []
            )
            continue
        if (value.startswith('"') and value.endswith('"')) or (
            value.startswith("'") and value.endswith("'")
        ):
            value = value[1:-1]
        data[key] = value
    return data


def _parse_yaml(text: str) -> dict[str, Any]:
    if _HAS_YAML:
        loaded = _yaml.safe_load(text)
        if loaded is None:
            return {}
        if not isinstance(loaded, dict):
            raise ValueError("frontmatter must be a YAML mapping")
        return loaded
    return _minimal_yaml_parse(text)


def _line_for_key(text: str, key: str, fm_start_line: int) -> int:
    """Return a best-effort 1-indexed line number for `key:` in the file."""
    for offset, line in enumerate(text.splitlines(), start=1):
        if re.match(rf"^\s*{re.escape(key)}\s*:", line):
            return offset
    return fm_start_line


def _err(messages: list[str], path: str, line: int, reason: str) -> None:
    messages.append(f"{path}:{line} — {reason}")


def validate_path(path: str) -> list[str]:
    """Return a list of human-readable error strings; empty list means valid."""
    errors: list[str] = []
    if not os.path.isfile(path):
        _err(errors, path, 0, "file not found")
        return errors

    raw = _read_text(path)
    fm_text, fm_start = _extract_frontmatter(raw)
    if fm_text is None:
        _err(errors, path, 1, "no YAML frontmatter found")
        return errors

    try:
        data = _parse_yaml(fm_text)
    except Exception as exc:  # noqa: BLE001
        _err(errors, path, fm_start, f"YAML parse error: {exc}")
        return errors

    # Required: name
    name_line = _line_for_key(raw, "name", fm_start)
    name = data.get("name")
    if name is None:
        _err(errors, path, fm_start, "missing required field: name")
    elif not isinstance(name, str) or not name.strip():
        _err(errors, path, name_line, "field 'name' must be a non-empty string")
    elif not NAME_RE.match(name):
        _err(
            errors,
            path,
            name_line,
            f"field 'name' must be kebab-case (^[a-z][a-z0-9-]{{0,63}}$); got {name!r}",
        )

    # Required: description
    desc_line = _line_for_key(raw, "description", fm_start)
    description = data.get("description")
    if description is None:
        _err(errors, path, fm_start, "missing required field: description")
    elif not isinstance(description, str) or not description.strip():
        _err(errors, path, desc_line, "field 'description' must be a non-empty string")
    elif len(description.strip()) < MIN_DESCRIPTION_LEN:
        _err(
            errors,
            path,
            desc_line,
            f"field 'description' must be ≥ {MIN_DESCRIPTION_LEN} characters",
        )

    # Recommended (only validated if present)
    if "license" in data:
        lic = data["license"]
        if not isinstance(lic, str) or not lic.strip():
            _err(errors, path, _line_for_key(raw, "license", fm_start),
                 "field 'license' must be a non-empty string when present")
    if "version" in data:
        ver = data["version"]
        if not isinstance(ver, str) or not VERSION_RE.match(ver):
            _err(errors, path, _line_for_key(raw, "version", fm_start),
                 "field 'version' must match semver MAJOR.MINOR.PATCH when present")
    if "tags" in data:
        tags = data["tags"]
        if not isinstance(tags, list) or not all(isinstance(t, str) for t in tags):
            _err(errors, path, _line_for_key(raw, "tags", fm_start),
                 "field 'tags' must be a list of strings when present")

    return errors


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: validate_skill.py <path> [<path> ...]", file=sys.stderr)
        return 2

    any_failed = False
    for path in argv[1:]:
        errors = validate_path(path)
        if errors:
            any_failed = True
            for msg in errors:
                print(msg, file=sys.stderr)
    return 1 if any_failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
