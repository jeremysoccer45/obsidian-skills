---
title: "QB-IMPROVE — Final Backlog (public repo scope)"
run_id: improve-2026-05-09-2329
generated_by: qb-pragmatist
generated_at: 2026-05-10
scope: public-repo-only
target_repo: C:\Users\jerem\Projects\obsidian-skills
budget_hours: 4
---

# Final Backlog — Public obsidian-skills Repo

## Scope filter applied

The skeptic's headline finding stands: gap-analyst conflated three surfaces (public repo, private vault, private `~/.claude/skills/`). Per user-resolved scope decision, this run targets **only the public `obsidian-skills` repo**. The following classes of items were rejected:

**Rejected — already exists privately (would be re-publishing user-specific code):**
- "Missing skill: podcast/audio source ingest" — covered by 5 private skills (`/obsidian-summarize-youtube`, `/obsidian-summarize-space`, `/transcribe-space`, `/obsidian-summarize-pixel-recording`, `/obsidian-summarize-youtube-notebooklm`)
- "No entity-graph query skill" — `/obsidian-entity-report` and `/obsidian-ask` exist privately
- "Missing skill: position/portfolio tracker" — Jeremy-specific (`/obsidian-stock-talk-update`, `/scan-momentum`); pure scope creep for a public lib
- "No shared helper library" as proposed — extracting `vault_ingest.py` would publish vault-private logic. Replaced with a docs-only "ingest patterns" reference.
- "Missing ingest skill: GitHub PRs/issues + RSS" — depend on MCP setup or polling infra; out of scope for an unattended overnight on a docs/tooling repo.

**Rejected — wrong-host architectural mismatch (skeptic section "Hot cache pattern specifically"):**
- Hot cache (`wiki/hot.md`) — collides with existing `HANDOFF.md` + SessionStart hook; relies on known-broken hook STDOUT (anthropics/claude-code#10875); wrong host (this is a tooling repo, not a wiki). **NOT shipped as a skill or as infra.** Shipped instead as a `references/` doc so users can apply the pattern to their own vaults.
- Three-layer architecture (`.raw/` + `wiki/`) — same wrong-host problem; would catalog nothing.
- DragonScale M1-M4, manifest delta-tracking, agent-dispatch concept, multi-agent symlinks — all assume the repo IS a wiki. Same rejection.

**Rejected — risk-flagged or low-priority:**
- "Defuddle timeout handling" — community-maintained skill (PR #64 just landed); needs upstream coordination, not a unilateral overnight edit
- "Sentiment/mood tracking" — analyst self-flagged as "very low priority"
- "Test coverage gap" as proposed — too vague; merged into the linter item (skeptic explicitly recommended this merge)

**Net buildable:** 7 items, sequenced by dependency, fitting ~4h.

---

## Ranked items (sequenced for executor)

### 1. property-schema-doc — Define the canonical SKILL.md frontmatter schema  [S]
- **Rationale:** Skeptic identified that the proposed linter, test harness, and frontmatter-schema gaps all depend on a written schema first. Without this, every downstream item flounders. Prerequisite for items 2 and 3.
- **Owned files:**
  - `C:\Users\jerem\Projects\obsidian-skills\docs\SKILL_SCHEMA.md` (new)
- **Regression test:** File exists and contains a YAML code block listing required fields (`name`, `description`) and recommended fields (`license`, `version`, `tags`). Manual grep: file references all 5 existing skills' actual frontmatter shape (verified by reading each `skills/*/SKILL.md`).
- **Depends on:** none

### 2. skill-md-linter — Python validator for SKILL.md frontmatter  [M]
- **Rationale:** Gap-analyst flagged "No skill CLI linter" (S severity). Skeptic explicitly recommended merging the broader "test coverage gap" into this single item — markdown skills don't unit-test, they validate. Catches malformed skills before install. High leverage for any future contributor.
- **Owned files:**
  - `C:\Users\jerem\Projects\obsidian-skills\tools\validate_skill.py` (new) — reads `SKILL.md`, parses YAML frontmatter, validates against schema from item 1, exits non-zero with line-numbered errors on failure
  - `C:\Users\jerem\Projects\obsidian-skills\tools\README.md` (new) — usage docs
- **Regression test:** `python tools/validate_skill.py skills/defuddle/SKILL.md` exits 0. `python tools/validate_skill.py skills/obsidian-cli/SKILL.md skills/obsidian-bases/SKILL.md skills/obsidian-markdown/SKILL.md skills/json-canvas/SKILL.md` all exit 0. Test against a synthetic broken fixture (`tools/test_fixtures/missing_name.md`) exits non-zero.
- **Depends on:** property-schema-doc

### 3. ci-validate-skills — GitHub Actions workflow running the linter on PRs  [S]
- **Rationale:** Gap-analyst flagged "Test coverage gap" with CI as the proposed shape. With a real linter from item 2, CI is now meaningful: every PR auto-validates all 5 skills. Cheap insurance; signals to contributors that the repo has standards.
- **Owned files:**
  - `C:\Users\jerem\Projects\obsidian-skills\.github\workflows\validate-skills.yml` (new)
- **Regression test:** Workflow file is valid YAML (`python -c "import yaml; yaml.safe_load(open('.github/workflows/validate-skills.yml'))"` succeeds). Workflow runs `validate_skill.py` against every `skills/*/SKILL.md` via shell glob. Job has `runs-on: ubuntu-latest` and Python setup step.
- **Depends on:** skill-md-linter

### 4. readme-skill-index — README skill index with public/private disclosure  [S]
- **Rationale:** Gap-analyst flagged this as M severity. Skeptic refined: must explicitly disclose the public/private split or external users will see "5 skills" and miss that the user has 30+ private ones. Onboarding gold for outside contributors.
- **Owned files:**
  - `C:\Users\jerem\Projects\obsidian-skills\README.md` (modify) — add "Skills in this repo" table (5 rows, columns: skill, purpose, source-type) AND a "Note on private skills" subsection clarifying that the user's personal vault skills live in `~/.claude/skills/` and are not part of this repo's scope
- **Regression test:** `grep -c "^| " README.md` returns at least 6 (header + 5 skill rows). README contains both literal strings: "Skills in this repo" and "private". Each of the 5 skill names (`defuddle`, `json-canvas`, `obsidian-bases`, `obsidian-cli`, `obsidian-markdown`) appears in the table.
- **Depends on:** none

### 5. wiki-pattern-reference — Document the LLM Wiki / hot-cache pattern as a reference, not infra  [M]
- **Rationale:** The reference repo's "killer insight" (hot cache + three-layer architecture) is a real, generalizable pattern — but the skeptic showed it is the wrong infrastructure for THIS repo (collides with HANDOFF.md, wrong host, broken-hook dependency). The honest move: ship it as a `references/` doc that explains the pattern so any user can apply it to *their* vault. Captures the value without taking on the wrong-host risk.
- **Owned files:**
  - `C:\Users\jerem\Projects\obsidian-skills\references\llm-wiki-pattern.md` (new) — explains three-layer (`.raw/` + `wiki/` + `CLAUDE.md`), hot-cache file shape (~500 words: Last Updated / Key Facts / Recent Changes / Active Threads), index+log dual catalog. Includes the documented risks: hook STDOUT bug (cite anthropics/claude-code#10875), overwrite-on-stop danger, host-collision warning if user already has HANDOFF.md.
- **Regression test:** File exists. Contains the literal section headings `## Hot Cache`, `## Three-Layer Architecture`, `## Risks and Caveats`. Cites the GitHub issue number `10875`. Cross-references the reference repo URL.
- **Depends on:** none

### 6. workflows-doc — Cross-skill workflow examples (public-only)  [S]
- **Rationale:** Gap-analyst low-priority but high-onboarding-value. Skeptic conditioned on the public/private decision being made first — that's now resolved (item 4). Shows external users how the 5 public skills compose (e.g., `defuddle` → `obsidian-markdown` → `obsidian-cli`).
- **Owned files:**
  - `C:\Users\jerem\Projects\obsidian-skills\docs\WORKFLOWS.md` (new)
- **Regression test:** File exists. Contains at least 2 example workflows. Every skill name referenced appears in `skills/` directory (no broken references to private skills — grep MUST NOT find any of: `summarize-youtube`, `entity-report`, `ask-vault`, `weekly-learnings`, `stock-talk`, `schedule-meeting` in `WORKFLOWS.md`).
- **Depends on:** readme-skill-index

### 7. bases-formula-cookbook — Formula library for the Obsidian Bases skill  [S]
- **Rationale:** Gap-analyst flagged as low-severity but skeptic explicitly listed it under "keep as-is" — pure docs, high utility, self-contained. Reduces copy-paste for power users; high leverage for the existing `obsidian-bases` skill.
- **Owned files:**
  - `C:\Users\jerem\Projects\obsidian-skills\skills\obsidian-bases\references\FORMULA_COOKBOOK.md` (new)
  - `C:\Users\jerem\Projects\obsidian-skills\skills\obsidian-bases\SKILL.md` (modify) — add 1-line link to the cookbook under references/
- **Regression test:** Cookbook exists at the path. Contains at least 5 documented formulas (count via `grep -c "^### " skills/obsidian-bases/references/FORMULA_COOKBOOK.md` >= 5). `SKILL.md` contains literal string `FORMULA_COOKBOOK.md`. Linter from item 2 still passes against modified SKILL.md.
- **Depends on:** skill-md-linter (so the linter regression-validates the SKILL.md modification)

---

## Effort total

| # | Item | Effort |
|---|------|--------|
| 1 | property-schema-doc | S (~25min) |
| 2 | skill-md-linter | M (~75min) |
| 3 | ci-validate-skills | S (~20min) |
| 4 | readme-skill-index | S (~25min) |
| 5 | wiki-pattern-reference | M (~50min) |
| 6 | workflows-doc | S (~25min) |
| 7 | bases-formula-cookbook | S (~30min) |

**Total estimate: ~4h 10min** — fits the 4h execute budget with light slack for friction.

## Sequencing rationale

- **Items 1 → 2 → 3** is the validation chain (schema → linter → CI). Each unlocks the next; cannot parallelize.
- **Item 4 (README)** is independent; can run in parallel with chain above.
- **Item 5 (wiki-pattern reference)** is independent docs; safe to parallelize.
- **Item 6 (workflows)** depends on item 4 (must reference the agreed-upon public set).
- **Item 7 (formula cookbook)** depends on item 2 (linter must validate the modified SKILL.md).

Suggested executor wave order: [1] → [2, 4, 5 in parallel] → [3, 6, 7 in parallel].
