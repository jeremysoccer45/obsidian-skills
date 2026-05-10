---
title: "QB-IMPROVE — Gap Analysis"
run_id: improve-2026-05-09-2329
generated_by: gap-analyst
generated_at: 2026-05-09
---

# Gap Analysis — obsidian-skills

## Inventory snapshot

**Public repo** (`skills/`): 5 skills
- Markdown tooling (3): `obsidian-markdown`, `obsidian-bases`, `json-canvas`
- Content fetching (1): `defuddle`
- CLI integration (1): `obsidian-cli`

**Vault-specific skills** (referenced in QB: `skills/wiki*` and `skills/autoresearch`):
- Ingestion: `wiki-ingest`
- Querying: `wiki-query`
- Linting: `wiki-lint`
- Discovery: `autoresearch`, `wiki-fold`
- Saving: `wiki-save`

**User's vault** (`C:\Users\jerem\Obsidian\Vault\`):
- Ingestion orchestrator: `vault_ingest.py` (writes summaries, raw transcripts, entities, manages mention counts)
- 4 custom analysis skills live outside this repo: `ask-vault`, `entity-report`, `weekly-learnings`, `schedule-meeting`

**Helper libraries**: No `_lib/` exists in public repo. Ingestion logic (entity detection, frontmatter handling, mention counting) is private to the vault.

---

## Gaps

### High severity

- **[M] Missing skill: podcast/audio source ingest** — User has transcripts and videos but no dedicated skill to extract, summarize, and ingest (podcast/YouTube transcripts, Twitter Spaces). Currently requires manual steps. Payoff: unlock full media lifecycle ingestion.
  - Implied files: `skills/obsidian-ingest-podcast/SKILL.md` + shared frontmatter template in `skills/_lib/templates/` (if lib created)

- **[L] No shared helper library** — Entity detection, frontmatter validation, duplicate prevention, mention counting is siloed in `vault_ingest.py`. If other repos/projects want to ingest, they fork code. Payoff: reusable ingestion primitives + consistency across mirrors.
  - Implied files: `skills/_lib/vault_ingest.py`, `skills/_lib/templates/source-summary.md`, `skills/_lib/entity_stubs.py`

- **[M] No entity-graph query skill for public repo** — The vault has rich cross-entity queries but no standalone skill in `obsidian-skills`. `/obsidian-ask` is vault-specific. Payoff: discoverable, reusable entity queries for any Obsidian setup.
  - Implied files: `skills/obsidian-entity-query/SKILL.md`

- **[M] Missing source type: RSS/feeds** — News, Substack, blog feeds have no ingestion path. Payoff: auto-ingest newsletters + curated feeds without manual copy-paste.
  - Implied files: `skills/obsidian-ingest-rss/SKILL.md`

### Medium severity

- **[M] No skill index or README cross-reference** — README lists 5 skills, vault skills are in separate .claude/ folder. No one-stop inventory. User discovers via `/find-skills` or trial. Payoff: faster onboarding + discoverability.
  - Implied files: update `README.md` with skills table (purpose, scope, source types)

- **[M] Missing skill: position/portfolio tracker** — User tracks entities (people, companies) + learns about them but no dedicated skill to track thesis, conviction, portfolio positioning over time. Payoff: thesis management + conviction decay alerts.
  - Implied files: `skills/obsidian-position-tracker/SKILL.md`

- **[M] No shared frontmatter/property schema** — Each skill may invent its own `source_type`, `summary_date`, `entity_mentions`. No canonical property spec. Payoff: consistent querying + Bases filters across all source types.
  - Implied files: `skills/_lib/PROPERTY_SCHEMA.md`

- **[M] Missing ingest skill: GitHub PRs/issues** — No way to ingest GitHub activity into vault (discussions, PR reviews, issue closures). Payoff: auto-track open-source contributions + code review themes.
  - Implied files: `skills/obsidian-ingest-github/SKILL.md` + MCP integration

- **[M] Test coverage gap** — No unit tests for skill workflows. If user modifies a skill, no safety net. Payoff: confidence in edits + catch regressions.
  - Implied files: `tests/`, GitHub Actions CI, `skills/*/test-*.sh`

- **[S] No skill CLI linter** — No way to validate `SKILL.md` structure, check for required fields (`name`, `description`), detect syntax errors. Payoff: catch malformed skills before install.
  - Implied files: `scripts/lint-skill.sh` or `tools/skill-validator.py`

### Low severity

- **[S] Cross-skill example gallery missing** — README shows each skill in isolation. No "ingest YouTube → entity-report → schedule meeting" workflow doc. Payoff: users see combinatorial power.
  - Implied files: `docs/WORKFLOWS.md` or `examples/` folder

- **[S] No migration guide for existing Obsidian vaults** — Users with live vaults don't know how to adopt `obsidian-skills` without breaking existing structure. Payoff: lower friction for adoption.
  - Implied files: `docs/MIGRATION.md`

- **[S] Defuddle skill has no timeout handling** — Long-running parses can hang. No retry/fallback. Payoff: robustness in batch ingest.
  - Implied files: update `skills/defuddle/SKILL.md` with timeout, fallback behavior

- **[S] JSON Canvas skill lacks diagram-template library** — Users create canvases from scratch each time. No pre-built templates (research canvas, project board, timeline). Payoff: faster canvas authoring.
  - Implied files: `skills/json-canvas/references/TEMPLATES.md`

- **[S] No sentiment/mood tracking for sources** — Each source has entities but no way to track author sentiment, tone shift, urgency over time. Payoff: detect narrative drift.
  - Implied files: `skills/obsidian-ingest-sentiment/SKILL.md` (very low priority—polish feature)

- **[S] Obsidian Bases skill lacks formula library** — Power users create same formulas repeatedly (days-until-due, status-icon, etc.). No repo of battle-tested formulas. Payoff: less copy-paste, more focus on domain logic.
  - Implied files: `skills/obsidian-bases/references/FORMULA_COOKBOOK.md`

---

## Surfaced patterns

**1. Siloed ingestion logic**: `vault_ingest.py` is private; reusable primitives (entity detection, mention counts, frontmatter templates) should be `_lib/`. Creates friction if another project wants similar patterns.

**2. Vault-specific vs. public-repo tension**: The most powerful skills (`wiki-ingest`, `wiki-query`, `entity-report`, `ask-vault`) live outside this repo. Users discovering `obsidian-skills` don't see them. Consider a `skills/obsidian-vault-*` namespace in the public repo pointing to vault implementations for reference.

**3. Source-type explosion without coordination**: If every new media type (podcast, Reddit, Substack, SEC filings) gets its own skill, the skill list balloons. Suggest: one generic `obsidian-ingest-sources` skill with pluggable parsers in `_lib/sources/`, or a clear "ingest patterns" doc.

**4. No CI/validation layer**: Skills are published as-is. No automated checks for SKILL.md correctness, reference validity, or example syntax. Adding a `scripts/validate-skills.sh` (run pre-commit) would catch 80% of user issues early.

**5. Cross-link discovery**: The graphify report shows low cohesion among communities — skills are islands. Suggest: update README with a "skill dependency tree" or "recommended install order" to show relationships.

**6. Missing "Bases as a service" paradigm**: Obsidian Bases can be used as query interfaces to the vault, but no skill teaches "create a Base to explore your source index by type/date/entity". Payoff: empower users to self-serve analytics.

