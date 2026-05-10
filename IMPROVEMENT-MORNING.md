# IMPROVEMENT-MORNING.md — QB-IMPROVE Run `improve-2026-05-09-2329`

**Run started:** 2026-05-09 23:29 (local)
**Run ended:** 2026-05-10 08:28 (local)
**Wall-clock used:** ~9h elapsed (much of it idle / paused for a scope decision); active execute time well under the 4h budget
**Mode:** analytically-useful + reference-comparison
**Reference:** [github.com/AgriciDaniel/claude-obsidian](https://github.com/AgriciDaniel/claude-obsidian) (Karpathy LLM Wiki pattern)
**Final scope:** public obsidian-skills repo only

## Phase results

| Phase | Status | Outputs |
|---|---|---|
| 1 ANALYZE | ✅ | `analysis/gaps.md` (4H/7M/6L gaps), `analysis/reference-deltas.md` (5H/3M/3L deltas) |
| 2 PRIORITIZE | ✅ (with REPLANNING) | `analysis/skeptic-critique.md`, `analysis/BACKLOG.md` |
| 3 PLAN | ✅ | `PLAN.md` (3-wave dependency-ordered) |
| 4 EXECUTE | ✅ (7/7 PASS) | 7 atomic commits, 0 BLOCKED |
| 5 WRAP | ✅ | this file |

**Replanning event:** the qb-skeptic surfaced a load-bearing problem during PRIORITIZE — the gap-analyst had conflated three distinct surfaces (public `obsidian-skills` repo / private `~/.claude/skills/` / the user's vault). User-resolved scope decision: target the public repo only. Pragmatist re-ranked the backlog with this filter, dropping items that already exist privately or would publish vault-private logic.

## Before / after capability comparison

| Capability | Before | After |
|---|---|---|
| Canonical SKILL.md frontmatter schema | Implicit; new contributors had to grep examples | Documented in `docs/SKILL_SCHEMA.md` with required vs recommended fields |
| Catch malformed SKILL.md before install | Manual review only | `python tools/validate_skill.py skills/*/SKILL.md` runs the lint, exit-code-driven |
| CI on contributor PRs | None | `.github/workflows/validate-skills.yml` runs the linter + tests on every PR + push |
| Repo-level skill index | Buried in folder listing | Top-level table in `README.md` linking each of the 5 skills + a "Note on private skills" disclosing the public/private split |
| LLM Wiki / hot-cache pattern documentation | Not in this repo | `references/llm-wiki-pattern.md` documents the pattern with risks (hook STDOUT bug #10875, host-collision warnings) for users who want to apply it to their vault |
| Cross-skill workflow examples | None — users had to compose mentally | `docs/WORKFLOWS.md` has 3 worked examples (web→vault, visual-map, database-view) using only public skills |
| Obsidian Bases formula reference | Required reading the official docs | `skills/obsidian-bases/references/FORMULA_COOKBOOK.md` — 7 vetted examples (date arithmetic, conditional rendering, list operations, string matching, frontmatter defaults, parent-folder lookups, file age) |
| Test infrastructure for tooling | None | `tools/test_validate_skill.py` — 5 unit tests, runs via `python -m unittest discover -s tools` |

## Files changed (high-level)

```
12 files changed, 967 insertions(+), 9 deletions(-)
```

**Added (10 new files):**
- `.github/workflows/validate-skills.yml`
- `docs/SKILL_SCHEMA.md`
- `docs/WORKFLOWS.md`
- `references/llm-wiki-pattern.md`
- `skills/obsidian-bases/references/FORMULA_COOKBOOK.md`
- `tools/README.md`
- `tools/test_fixtures/missing_name.md`
- `tools/test_fixtures/valid.md`
- `tools/test_validate_skill.py`
- `tools/validate_skill.py`

**Modified (2 files):**
- `README.md` — Skills index + private-skill disclosure
- `skills/obsidian-bases/SKILL.md` — single reference link to the formula cookbook (frontmatter unchanged)

**Atomic commits (7):**
```
aa59f83 feat(qb-improve/P7): add formula cookbook reference for obsidian-bases
3db465a feat(qb-improve/P6): add cross-skill workflow examples (public-only)
3df0594 feat(qb-improve/P3): add CI workflow that runs the SKILL.md linter
6c06218 feat(qb-improve/P5): document the LLM Wiki / hot-cache pattern as a reference
489cc10 feat(qb-improve/P4): add Skills index + private-skill disclosure to README
4f544f6 feat(qb-improve/P2): add SKILL.md linter (validate_skill.py)
8d2fb03 feat(qb-improve/P1): document canonical SKILL.md frontmatter schema
```

## Decisions worth remembering

1. **Hot-cache pattern was demoted from infra to docs.** The qb-skeptic flagged four blocking risks (collision with existing `HANDOFF.md` workflow, dependency on broken hook STDOUT bug `anthropics/claude-code#10875`, overwrite-on-stop danger, wrong-host architectural mismatch — this is a tooling repo not a wiki). The pragmatist's response: ship a `references/llm-wiki-pattern.md` doc that explains the pattern AND its risks so any user can apply it to their own vault, instead of bolting it into this repo. This captures the value without taking on the wrong-host risk.
2. **Linter is stdlib-first with PyYAML opportunism.** Falls back to a small inline parser so the validator works on any Python install. CI installs PyYAML but degrades gracefully if it's unavailable.
3. **Public/private split is now explicit in the README.** Future contributors will not be confused into thinking the 5 skills here are the totality of the user's setup.
4. **None of the existing 5 skills set the recommended `license`/`version`/`tags` fields.** The schema documents them as recommended-not-required to avoid breaking the existing skills. Backfilling these is a candidate item for a future improvement round.

## Remaining gaps (input for round N+1)

Items the pragmatist intentionally cut from THIS run that may deserve a future pass:

- **Backfill `license`/`version`/`tags` on the 5 existing SKILL.md files** so the linter can promote them from "recommended" to "required" later
- **Per-skill regression tests** — currently only the linter has tests. Each skill could have a smoke test (e.g., `defuddle` against a fixture HTML)
- **Schema-driven CONTRIBUTING.md** — the schema doc is great for understanding existing skills; a contributor-facing version would help PRs land cleanly
- **Defuddle timeout handling** — gap-analyst flagged this; requires upstream coordination with the original maintainer (PR #64 just landed) rather than unilateral edit
- **Generic "ingest patterns" reference doc** — separate from the LLM Wiki doc; would explain the de-facto ingestion-pipeline shape (`fetch → transcribe → summarize → write to vault`) without publishing the user's `vault_ingest.py` itself

## Recommended next

If this user wants another round on the public repo:
- `/qb-improve --requirements <path-to-list>` with the remaining-gaps list above

If this user wants to stop touching the public repo and improve elsewhere:
- The previous session already extended `/vault-health` and shipped `/vault-self-heal` for the vault. The natural next step there is the 3 surfaced-for-review items from that session (your own `Jeremy Linn` page, the under-linked `Graphify` entity, and the `IREN-NVIDIA 5GW Strategic Partnership` deal-naming variant).

## Run state

Final state file: `.qb/improve/improve-2026-05-09-2329/run-state.json`
Reference clone (kept for inspection): `.qb/improve/improve-2026-05-09-2329/reference/claude-obsidian/`
Analysis artifacts: `.qb/improve/improve-2026-05-09-2329/analysis/{gaps,reference-deltas,skeptic-critique,BACKLOG}.md`

---

*Generated by QB-IMPROVE Phase 5 WRAP on 2026-05-10.*

QB_IMPROVE_COMPLETE
