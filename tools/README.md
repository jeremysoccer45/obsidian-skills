# tools/

Repo-local utilities for maintaining the skill catalog.

## `validate_skill.py`

Lints `SKILL.md` frontmatter against the canonical schema in
[`docs/SKILL_SCHEMA.md`](../docs/SKILL_SCHEMA.md). Catches malformed skills
before they get installed by a downstream agent.

### Install

No install required — the script is stdlib-only. PyYAML is used opportunistically
when available (`pip install pyyaml`), but the built-in flat-YAML parser handles
every frontmatter shape currently in this repo.

### Usage

Validate a single skill:

```sh
python tools/validate_skill.py skills/defuddle/SKILL.md
```

Validate every skill in the catalog (shell glob):

```sh
python tools/validate_skill.py skills/*/SKILL.md
```

### Exit codes

| code | meaning |
| ---- | ------- |
| `0`  | every path passed validation |
| `1`  | at least one path failed validation |
| `2`  | bad CLI invocation (no paths supplied) |

Errors print to stderr in the form `<path>:<line> — <reason>` so editors
and CI can hop straight to the offending line.

### What is checked

**Required:**

- `name` — present, non-empty string, kebab-case (`^[a-z][a-z0-9-]{0,63}$`)
- `description` — present, non-empty string, ≥ 20 characters

**Recommended (validated only when present):**

- `license` — non-empty string
- `version` — semver `MAJOR.MINOR.PATCH`
- `tags` — list of strings

### Tests

```sh
python -m unittest discover -s tools -p "test_*.py"
```

The test suite covers: synthetic valid/invalid fixtures under `test_fixtures/`,
every real `skills/*/SKILL.md`, missing-file handling, and multi-path mixed
exit-code semantics.
