# QB-IMPROVE Round 2 — Ralph-Loop Orchestration Prompt

Read `.qb/improve/improve-2026-05-10-0843/run-state.json` for run config.

## Why a short prompt this round

Round 1 (`improve-2026-05-09-2329`) shipped 7 items and produced `IMPROVEMENT-MORNING.md` listing **5 explicit deferred items**. The user picked "Tackle the round 1 leftover backlog" — so this is **requirements-driven** mode. Skip ANALYZE + PRIORITIZE phases. Go straight to PLAN → EXECUTE → WRAP.

## Run config (snapshot)

- `run_id`: improve-2026-05-10-0843
- `parent_run`: improve-2026-05-09-2329
- `mode`: requirements-driven (round 1 leftovers)
- `scope`: public-repo-only (carried forward from round 1's resolved scope decision — same critique applies)
- `phase`: starts at `plan`
- `max_hours`: 6

## The 5 items (from round 1 IMPROVEMENT-MORNING.md § "Remaining gaps")

| ID | Title | Effort | Depends on |
|---|---|---|---|
| P1 | Backfill `license`/`version`/`tags` on the 5 existing SKILL.md files | S (~30min) | none |
| P2 | Per-skill smoke tests under `tests/` | M (~90min) | P1 (so smoke tests can verify against post-backfill metadata) |
| P3 | `CONTRIBUTING.md` — skill-author + contributor guidance | M (~45min) | none |
| P4 | Defuddle timeout handling — draft upstream PR (patch + PR body, no push) | S (~30min) | none |
| P5 | Generic `ingest-patterns` reference doc | M (~60min) | none |

Total: ~4h 15min execute time.

## Wave structure

- **Wave 1**: P1 alone (P2 depends on it)
- **Wave 2**: P2, P3, P4, P5 in parallel (4-way)

Total target wall-clock: ~2h serial, ~3h with overhead.

## Phase 1 — PLAN

Already done by parent orchestrator. The plan file IS this document. Update `state.phase = "execute"` and proceed.

## Phase 2 — EXECUTE

Same pattern as round 1:
- For each phase: spawn qb-implementer (TDD-first), then qb-validator. PASS → atomic commit. FAIL → re-implement (max 3 retries). 3 fails → BLOCKED, continue.
- Auto-commit format: `feat(qb-improve-r2/<phase-id>): <title>`

### P1 details

Backfill metadata on each of the 5 SKILL.md files. Use:
- `license: MIT` (matches `LICENSE` file at repo root)
- `version: 0.1.0` (initial; semver, will be bumped on future material changes)
- `tags`: per-skill, drawn from skill purpose. Suggested:
  - `defuddle`: `[web-extraction, markdown, content-cleaning]`
  - `json-canvas`: `[obsidian, canvas, knowledge-graphs, json]`
  - `obsidian-bases`: `[obsidian, bases, query, dataview-alternative]`
  - `obsidian-cli`: `[obsidian, cli, automation]`
  - `obsidian-markdown`: `[obsidian, markdown, frontmatter]`

CRITICAL: Do NOT modify any other frontmatter fields. The linter from round 1 P2 must still pass against each modified file.

Owned files: `skills/defuddle/SKILL.md`, `skills/json-canvas/SKILL.md`, `skills/obsidian-bases/SKILL.md`, `skills/obsidian-cli/SKILL.md`, `skills/obsidian-markdown/SKILL.md`.

Regression test:
- All 5 files still validate: `python tools/validate_skill.py skills/*/SKILL.md` exits 0
- Each file contains literal `license: MIT`, `version: 0.1.0`, `tags:`
- Existing `name` and `description` fields are unchanged (use grep to verify the pre-edit values are still present)

### P2 details

Per-skill smoke test framework. Approach:
- Create `tests/` at repo root (separate from `tools/test_validate_skill.py` which tests the linter)
- Smoke tests should be lightweight — they verify the skill is structurally well-formed AND, where possible, run a minimal end-to-end invocation
- For docs-only skills (e.g., `obsidian-bases`, `obsidian-markdown`), smoke test = "skill structure is sane" (SKILL.md present, has frontmatter, references that exist if SKILL.md links to them)
- For executable skills (e.g., `defuddle`), smoke test = "skill can be invoked on a fixture" (use a tiny local HTML fixture, run defuddle against it, assert non-empty markdown out)

Owned files:
- `tests/__init__.py` (new)
- `tests/test_smoke_skills.py` (new) — pytest-style or unittest-style, parameterized over the 5 skills
- `tests/fixtures/sample.html` (new — for defuddle test)
- Update `.github/workflows/validate-skills.yml` (modify) — add a step that runs `python -m unittest discover -s tests`

Regression test:
- `python -m unittest discover -s tests -p "test_*.py" -v` exits 0
- All 5 skills covered (5 test methods or 5 parametrized cases)
- CI workflow file is still valid YAML

### P3 details

`CONTRIBUTING.md` at repo root. Sections:
- **Welcome** — short intro
- **What's a skill?** — point to `docs/SKILL_SCHEMA.md`
- **Adding a new skill** — steps: create folder, write SKILL.md per schema, run linter, run smoke tests, open PR
- **Modifying existing skills** — bump `version` (semver), update tags if scope changes, regenerate references
- **Code style** — Python: stdlib-first; markdown: GitHub-flavored; commit messages: conventional commits
- **PR checklist** — boxes: linter passes, tests pass, README/index updated if new skill, CONTRIBUTING.md unchanged unless adding a new contribution type
- **Out of scope for this repo** — pointer to README's "Note on private skills" so contributors don't propose vault-personal features

Owned file: `CONTRIBUTING.md` (new).

Regression test:
- File exists at repo root
- Contains literal section headings: `## What's a skill?`, `## Adding a new skill`, `## Modifying existing skills`, `## PR checklist`
- Contains references to `docs/SKILL_SCHEMA.md` and `tools/validate_skill.py` (links present)

### P4 details

Defuddle timeout PR DRAFT — do not push. Per skeptic critique from round 1, this skill is community-maintained (PR #64 just landed) and unilateral commits would be rude.

Approach:
- Read `skills/defuddle/SKILL.md` and any helpers under `skills/defuddle/`
- Identify the timeout gap (likely: web-fetch timeout not configurable; defuddle skill fails opaquely on slow pages)
- Implement the patch on a local branch named `improve/defuddle-timeout-handling`
- Write a PR description draft to `.qb/improve/improve-2026-05-10-0843/draft-pr-defuddle-timeout.md` containing:
  - Title (one line)
  - Summary (2-3 sentences)
  - Motivation (why it matters)
  - Implementation notes (what changed, what's preserved)
  - Test plan (manual repro steps)
  - Backward compatibility statement
- Do NOT actually `git push` or open the PR. The user will review the patch + draft and decide.

Owned files (on branch `improve/defuddle-timeout-handling`):
- whatever defuddle helper file needs the patch
- `.qb/improve/improve-2026-05-10-0843/draft-pr-defuddle-timeout.md` (new — the draft body, on main branch since it's a planning artifact)

Regression test:
- Branch `improve/defuddle-timeout-handling` exists locally with at least one new commit (verify via `git log improve/defuddle-timeout-handling`)
- Draft PR file exists at the path above
- Linter still passes against modified `skills/defuddle/SKILL.md` (if that file was touched)
- The patch does NOT change the public skill interface (verify by diffing the SKILL.md frontmatter — it must be identical pre/post patch)

### P5 details

`references/ingest-patterns.md` — a generic reference for how source-ingestion pipelines are typically shaped, separate from (but complementary to) `references/llm-wiki-pattern.md`.

Goal: explain the de-facto pattern (`fetch → transcribe/scrape → extract entities → write structured note → archive raw → update index`) WITHOUT publishing the user's specific `vault_ingest.py` implementation.

Sections:
- **Why structured ingestion** — the case for a uniform shape across source types
- **The 6-step pipeline** — each step explained generically
- **Frontmatter contract** — what a "source note" frontmatter typically contains (source_type, source_id, source_url, source_date, category, entity lists)
- **Raw vs synthesized** — the immutability boundary
- **Wikilink hygiene** — how entity references compose with the pipeline
- **Adoption checklist** — files/folders/templates to create in your own vault

Owned file: `references/ingest-patterns.md` (new).

Regression test:
- File exists at `references/ingest-patterns.md`
- Contains all 6 section headings listed above (use `^## ` heading checks)
- Does NOT reference any private-skill names (same banned-string check as round 1 P6)
- Cross-references `references/llm-wiki-pattern.md` for the wiki-layer pattern

## Phase 3 — WRAP

After all phases complete OR cap hit, write `IMPROVEMENT-MORNING-r2.md` at project root (don't overwrite round 1's). Same shape as round 1's wrap report:
- Run summary (phases done / blocked / wall-clock)
- Before/after capability comparison (focused on what these 5 items unlocked)
- Files changed
- Remaining gaps for round 3
- Recommended next

Output `QB_IMPROVE_COMPLETE` to terminate the loop.

## Halt conditions

Same as round 1:
- 6h wall-clock cap
- 3 failed retries on a single phase → BLOCKED, continue
- Filesystem corruption / git conflict → halt + REPLANNING note in state
