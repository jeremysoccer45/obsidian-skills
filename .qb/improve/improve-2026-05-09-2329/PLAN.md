---
title: "QB-IMPROVE — Execution Plan"
run_id: improve-2026-05-09-2329
generated_at: 2026-05-10
scope: public-repo-only
target_repo: C:\Users\jerem\Projects\obsidian-skills
budget_hours: 4
---

# Execution Plan — Public obsidian-skills Repo

Source backlog: `.qb/improve/improve-2026-05-09-2329/analysis/BACKLOG.md`

## Wave structure

| Wave | Phases | Parallel? | Why ordered |
|---|---|---|---|
| 1 | P1 | — | Schema is prerequisite for linter (P2) |
| 2 | P2, P4, P5 | YES (3-way parallel) | All three are independent of each other after P1 |
| 3 | P3, P6, P7 | YES (3-way parallel) | Each depends on P2 or P4, all available after wave 2 |

Wall-clock budget per wave: ~75min for wave 2 (longest item P2 = 75min); waves 1 + 3 ~30min each. Total target: 2h 15min serial; ~3h with overhead.

---

## Phase 1: property-schema-doc  [S, ~25min]

**Goal:** Define the canonical SKILL.md frontmatter schema in writing.

**Owned files:**
- `docs/SKILL_SCHEMA.md` (new)

**Implementer instructions:**
- Read all 5 existing skills' frontmatter to extract the de-facto shape: `skills/defuddle/SKILL.md`, `skills/obsidian-cli/SKILL.md`, `skills/obsidian-bases/SKILL.md`, `skills/obsidian-markdown/SKILL.md`, `skills/json-canvas/SKILL.md`
- Write `docs/SKILL_SCHEMA.md` documenting:
  - Required fields: `name` (string, kebab-case), `description` (string)
  - Recommended fields: `license` (string), `version` (semver string), `tags` (list)
  - For each field: type, constraints, example value
  - Include a YAML code block with the canonical schema
- Cross-reference all 5 existing skills as compliance examples

**Validator regression test:**
- File exists at `docs/SKILL_SCHEMA.md`
- Contains a YAML code block (verify: `grep -c '^```yaml' docs/SKILL_SCHEMA.md` returns ≥ 1)
- References all 5 skill names: `defuddle`, `obsidian-cli`, `obsidian-bases`, `obsidian-markdown`, `json-canvas` (each must appear at least once)

**Depends on:** none

---

## Phase 2: skill-md-linter  [M, ~75min]

**Goal:** Python validator that catches malformed SKILL.md files before install.

**Owned files:**
- `tools/validate_skill.py` (new)
- `tools/README.md` (new)
- `tools/test_fixtures/missing_name.md` (new — synthetic broken fixture for negative test)
- `tools/test_fixtures/valid.md` (new — synthetic valid fixture for positive test)

**Implementer instructions (TDD-first):**
1. Write `tools/test_validate_skill.py` first with these cases:
   - Validating `tools/test_fixtures/valid.md` returns exit 0
   - Validating `tools/test_fixtures/missing_name.md` returns exit non-zero with line number in stderr
   - Validating each `skills/*/SKILL.md` returns exit 0
2. Then write `tools/validate_skill.py`:
   - CLI: `python validate_skill.py <path1> [<path2> ...]`
   - Parse YAML frontmatter (use stdlib + a tiny inline parser, or PyYAML if already a dep — check `requirements*.txt`/`pyproject.toml`)
   - Validate required: `name` (kebab-case regex), `description` (non-empty string)
   - Validate recommended fields if present (type checks)
   - On failure: print `<path>:<line> — <reason>` to stderr, exit 1
   - On success across all paths: exit 0
3. Write `tools/README.md` documenting CLI usage with examples

**Validator regression test:**
- `python tools/validate_skill.py skills/defuddle/SKILL.md` exits 0
- `python tools/validate_skill.py skills/obsidian-cli/SKILL.md skills/obsidian-bases/SKILL.md skills/obsidian-markdown/SKILL.md skills/json-canvas/SKILL.md` exits 0
- `python tools/validate_skill.py tools/test_fixtures/missing_name.md` exits non-zero
- `python tools/validate_skill.py tools/test_fixtures/valid.md` exits 0

**Depends on:** P1 (must reference the schema)

---

## Phase 3: ci-validate-skills  [S, ~20min]

**Goal:** GitHub Actions workflow runs the linter on every PR.

**Owned files:**
- `.github/workflows/validate-skills.yml` (new)

**Implementer instructions:**
- Workflow `name: Validate Skills`
- Triggers: `on: [pull_request, push]`
- Single job `validate` on `runs-on: ubuntu-latest`
- Steps: checkout → setup-python (3.11+) → install deps if any → run `python tools/validate_skill.py skills/*/SKILL.md` (use `find skills -name SKILL.md` if shell glob doesn't expand)
- Job fails if validator exits non-zero

**Validator regression test:**
- File is valid YAML: `python -c "import yaml; yaml.safe_load(open('.github/workflows/validate-skills.yml'))"` succeeds
- Contains literal `runs-on: ubuntu-latest`
- Contains literal `validate_skill.py` reference
- Job step runs against every skill (verify glob or find pattern present)

**Depends on:** P2

---

## Phase 4: readme-skill-index  [S, ~25min]

**Goal:** Add a skill index table to README + clearly document the public/private split.

**Owned files:**
- `README.md` (modify)

**Implementer instructions:**
- Read current `README.md`
- Add a new top-level section `## Skills in this repo` containing a markdown table:
  - Columns: Skill | Purpose | Source type
  - 5 rows, one per skill in `skills/`
  - Each skill name links to its `SKILL.md` (relative path)
- Add a new subsection `### Note on private skills` clarifying:
  - The user maintains ~30 personal skills under `~/.claude/skills/` that are NOT part of this public repo's scope
  - These private skills include vault ingestion (`/summarize-youtube`, `/summarize-space`), entity reports, and personal-workflow tools
  - This repo focuses on generally-applicable Obsidian-vault tooling
- Do not break existing README structure or links

**Validator regression test:**
- `grep -c "^| " README.md` returns ≥ 6 (header row + 5 skill rows)
- README contains literal strings: `Skills in this repo` and `private`
- Each skill name appears in the table: `defuddle`, `json-canvas`, `obsidian-bases`, `obsidian-cli`, `obsidian-markdown`

**Depends on:** none

---

## Phase 5: wiki-pattern-reference  [M, ~50min]

**Goal:** Document the LLM Wiki / hot-cache pattern as user-applicable reference material.

**Owned files:**
- `references/llm-wiki-pattern.md` (new — create `references/` dir if missing)

**Implementer instructions:**
- Read the comparator's deltas at `.qb/improve/improve-2026-05-09-2329/analysis/reference-deltas.md` for the pattern details (and the reference repo at `.qb/improve/improve-2026-05-09-2329/reference/claude-obsidian/wiki/` for concrete shapes)
- Write `references/llm-wiki-pattern.md` covering:
  - **Three-Layer Architecture** — `.raw/` (immutable source captures) + `wiki/` (curated synthesized notes) + `CLAUDE.md` (working memory). One paragraph each on purpose + what writes vs reads.
  - **Hot Cache** — file shape (~500 words), four sections (Last Updated, Key Facts, Recent Changes, Active Threads), what triggers writes (session end), what triggers reads (SessionStart, post-compaction).
  - **Index + Log Dual Catalog** — pair of files where index is curated and log is append-only.
  - **Risks and Caveats** — explicitly list:
    - Hook STDOUT bug `anthropics/claude-code#10875` (cite issue number)
    - Overwrite-on-stop danger if write fires unexpectedly
    - Host-collision warning for users who already have `HANDOFF.md` or a `/handoff` workflow
    - Manual-fallback requirement if hooks don't fire
  - **Adoption checklist** — short bulleted list of files to create + hooks to wire up

**Validator regression test:**
- File exists at `references/llm-wiki-pattern.md`
- Contains literal section headings: `## Hot Cache`, `## Three-Layer Architecture`, `## Risks and Caveats`
- Cites the GitHub issue number `10875`
- Cross-references the reference repo URL: `github.com/AgriciDaniel/claude-obsidian`

**Depends on:** none

---

## Phase 6: workflows-doc  [S, ~25min]

**Goal:** Cross-skill workflow examples using only public skills.

**Owned files:**
- `docs/WORKFLOWS.md` (new)

**Implementer instructions:**
- Write at least 2 worked examples showing how the 5 public skills compose, e.g.:
  - **Web → Vault**: `defuddle` (clean web article) → `obsidian-markdown` (frontmatter shape) → `obsidian-cli` (write into vault)
  - **Visual mapping**: `json-canvas` (build a canvas) → `obsidian-cli` (open in vault)
  - **Database views**: `obsidian-bases` (query) → reference into `obsidian-markdown` notes
- Each example: short prose intro → numbered steps → expected outcome
- DO NOT reference any private skills — only the 5 in `skills/`

**Validator regression test:**
- File exists at `docs/WORKFLOWS.md`
- Contains at least 2 example workflows (count `^## ` headings ≥ 2 under a workflows section)
- `grep -E "(summarize-youtube|entity-report|ask-vault|weekly-learnings|stock-talk|schedule-meeting)" docs/WORKFLOWS.md` returns NOTHING (no private skill references)

**Depends on:** P4 (the canonical public set is established by P4's README index)

---

## Phase 7: bases-formula-cookbook  [S, ~30min]

**Goal:** Formula reference library for the `obsidian-bases` skill.

**Owned files:**
- `skills/obsidian-bases/references/FORMULA_COOKBOOK.md` (new — create `references/` subdir if missing)
- `skills/obsidian-bases/SKILL.md` (modify — add 1-line link to cookbook)

**Implementer instructions:**
- Read existing `skills/obsidian-bases/SKILL.md` to understand what formulas are already mentioned
- Build a cookbook with at least 5 documented formulas, each with:
  - `### <Formula name>` heading
  - One-sentence description
  - Code block with the formula
  - Expected result example
- Topics to cover (pick 5+): date arithmetic, conditional rendering, list operations, string manipulation, frontmatter access, file metadata
- Modify `SKILL.md` to add a single line under any existing references/ section (or add such a section if missing): `- references/FORMULA_COOKBOOK.md - common formula patterns`

**Validator regression test:**
- Cookbook exists at `skills/obsidian-bases/references/FORMULA_COOKBOOK.md`
- `grep -c "^### " skills/obsidian-bases/references/FORMULA_COOKBOOK.md` ≥ 5
- `skills/obsidian-bases/SKILL.md` contains literal string `FORMULA_COOKBOOK.md`
- `python tools/validate_skill.py skills/obsidian-bases/SKILL.md` exits 0 (the linter from P2 still passes against the modified SKILL.md)

**Depends on:** P2 (linter must validate the modified SKILL.md as part of its regression test)

---

## Halt conditions

- Wall-clock cap reached (compare `state.start_time` to now; halt at 6 hours)
- Same phase fails validation 3 times → mark BLOCKED in `state.blocked_tasks`, continue to next phase
- Filesystem corruption or git conflict → halt, write `REPLANNING:` to state, surface to user

## Commit policy

After each PASS validation: `git add <owned files for that phase> && git commit -m "feat(qb-improve/<phase-id>): <phase title>"`. Do NOT batch multiple phases into one commit — atomic per phase so any single phase can be reverted cleanly.

## Wave-by-wave executor instructions

**Wave 1** — execute P1 alone. After PASS + commit, advance to wave 2.

**Wave 2** — execute P2, P4, P5 in parallel (3 implementer agents in one Agent batch). When all three return: spawn 3 validators in parallel. Per-phase: PASS → commit; FAIL → re-implement (max 3 retries).

**Wave 3** — execute P3, P6, P7 in parallel. Same validator/commit pattern.

After all phases done OR cap hit: advance `state.phase = "wrap"`.
