"""Smoke tests for every skill in `skills/`.

Two suites:

1. `TestSkillStructure` — for each `skills/<name>/SKILL.md`, assert it exists,
   parses cleanly, declares the matching `name`, and that every relative-path
   markdown link inside it resolves to a real file on disk.
2. `TestDefuddleEndToEnd` — best-effort end-to-end exercise of the defuddle
   skill against `tests/fixtures/sample.html`. Skipped (with a clear reason)
   when defuddle ships only documentation and no executable helper.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

# Make repo-root importable so we can reuse the validator's frontmatter parser.
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.validate_skill import (  # noqa: E402  (import after sys.path tweak)
    _extract_frontmatter,
    _parse_yaml,
)

SKILLS_DIR = REPO_ROOT / "skills"
FIXTURE_HTML = REPO_ROOT / "tests" / "fixtures" / "sample.html"

# Matches markdown link targets like `](references/EXAMPLES.md)` or
# `](FOO.md)` — anything that is not absolute (starts with /) and not a URL.
RELATIVE_LINK_RE = re.compile(r"\]\((?!https?://|mailto:|/)([^)#]+)(?:#[^)]*)?\)")

# Strip inline code spans (`...`) and fenced code blocks (```...```) before
# scanning for links — example/illustrative link syntax inside code is not a
# real link to verify.
FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")


def _strip_code(text: str) -> str:
    return INLINE_CODE_RE.sub("", FENCED_CODE_RE.sub("", text))


def _discover_skills() -> list[Path]:
    if not SKILLS_DIR.is_dir():
        return []
    return sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())


class TestSkillStructure(unittest.TestCase):
    """Per-skill structural checks, run as one subTest per skill directory."""

    def test_every_skill(self) -> None:
        skills = _discover_skills()
        self.assertGreaterEqual(
            len(skills), 1, "expected at least one skill under skills/"
        )
        for skill_dir in skills:
            with self.subTest(skill=skill_dir.name):
                skill_md = skill_dir / "SKILL.md"
                self.assertTrue(
                    skill_md.is_file(), f"missing SKILL.md for {skill_dir.name}"
                )
                raw = skill_md.read_text(encoding="utf-8")
                self.assertTrue(raw.strip(), f"SKILL.md is empty for {skill_dir.name}")

                fm_text, _ = _extract_frontmatter(raw)
                self.assertIsNotNone(
                    fm_text, f"no YAML frontmatter in {skill_md}"
                )
                data = _parse_yaml(fm_text)
                self.assertIsInstance(
                    data, dict, f"frontmatter must parse to a mapping in {skill_md}"
                )

                declared_name = data.get("name")
                self.assertEqual(
                    declared_name,
                    skill_dir.name,
                    f"frontmatter name {declared_name!r} != directory "
                    f"{skill_dir.name!r}",
                )

                # Resolve every relative-path markdown link (excluding
                # examples that appear inside code blocks/spans).
                scannable = _strip_code(raw)
                for match in RELATIVE_LINK_RE.finditer(scannable):
                    target = match.group(1).strip()
                    if not target or target.endswith("/"):
                        continue
                    resolved = (skill_md.parent / target).resolve()
                    self.assertTrue(
                        resolved.is_file(),
                        f"broken link in {skill_md}: {target!r} -> {resolved}",
                    )


def _find_defuddle_helper() -> Path | None:
    """Return a path to a defuddle helper script, or None if doc-only."""
    skill_dir = SKILLS_DIR / "defuddle"
    if not skill_dir.is_dir():
        return None
    for pattern in ("*.py", "*.sh", "package.json"):
        for hit in skill_dir.glob(pattern):
            return hit
    return None


class TestDefuddleEndToEnd(unittest.TestCase):
    """Exercise the defuddle skill against the local HTML fixture, if possible."""

    def test_defuddle_extracts_article_text(self) -> None:
        helper = _find_defuddle_helper()
        if helper is None:
            self.skipTest(
                "defuddle is documentation-only — no executable smoke path"
            )

        self.assertTrue(
            FIXTURE_HTML.is_file(), f"fixture missing: {FIXTURE_HTML}"
        )

        if helper.suffix == ".py":
            cmd = [sys.executable, str(helper), str(FIXTURE_HTML)]
        elif helper.suffix == ".sh":
            cmd = ["bash", str(helper), str(FIXTURE_HTML)]
        else:  # package.json — assume `defuddle parse <path> --md` is wired up
            cmd = ["defuddle", "parse", str(FIXTURE_HTML), "--md"]

        try:
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=30, check=False
            )
        except (FileNotFoundError, OSError) as exc:
            self.skipTest(f"defuddle helper not invokable in this env: {exc}")

        combined = (result.stdout or "") + (result.stderr or "")
        self.assertIn(
            "quick brown fox",
            combined.lower(),
            f"defuddle output missing fixture sentinel; output:\n{combined[:500]}",
        )


if __name__ == "__main__":
    unittest.main()
