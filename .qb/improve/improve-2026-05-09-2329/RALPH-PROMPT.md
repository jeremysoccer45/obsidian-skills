# QB-IMPROVE Ralph-Loop Orchestration Prompt

Read `.qb/improve/improve-2026-05-09-2329/run-state.json` for run config.

This is the detailed orchestration that the inline ralph-loop arg pointed at.
Execute the phase indicated in `state.phase` and update state when each phase completes.

## Run config (snapshot)

- `run_id`: improve-2026-05-09-2329
- `run_type`: improve
- `sandbox_root`: `C:\Users\jerem\Projects\obsidian-skills`
- `max_hours`: 6
- `mode`: analytically-useful + reference-comparison
- `reference_path`: `.qb/improve/improve-2026-05-09-2329/reference/claude-obsidian/` (cloned from https://github.com/AgriciDaniel/claude-obsidian — Karpathy LLM Wiki pattern)
- `phase`: starts at `analyze`

## Project context

`obsidian-skills` is the open-source skill collection that powers an Obsidian vault knowledge-graph workflow. Each `skills/` subdirectory is a Claude-Code-installable skill with a `SKILL.md` + helper scripts. The vault lives at `C:\Users\jerem\Obsidian\Vault\` (separate from this repo). The shared helper `_lib/vault_ingest.py` is the ingestion orchestrator for source-summary skills (`/summarize-youtube`, `/summarize-space`, etc.). Earlier this same session, we shipped a `/vault-self-heal` skill and extended `/vault-health` with 5 new audit categories.

Key files for context:
- `README.md` — project overview
- `CLAUDE.md` — project conventions
- `skills/` — every installable skill
- `graphify-out/GRAPH_REPORT.md` — code knowledge graph

## The 5 phases (run sequentially, update state.phase between each)

### Phase 1 — ANALYZE (parallel)

Dispatch TWO subagents in parallel:

**Agent A: gap-analyst** — Goal: Make obsidian-skills more analytically useful.
- Read README.md, CLAUDE.md, AGENTS.md (vault), and walk `skills/` to inventory existing capabilities
- Identify capability gaps: what could a user reasonably want to ask of this vault that the current skills can't answer? What source types are missing? What helper utilities are weak/duplicated? What testing or review tooling is absent?
- Produce `.qb/improve/improve-2026-05-09-2329/analysis/gaps.md` with a prioritized list of gaps, each tagged with severity (high/med/low) and rough effort (S/M/L).

**Agent B: comparator** — Goal: Find adoptable patterns from the reference.
- Walk `reference/claude-obsidian/` thoroughly — pay special attention to `wiki/`, `WIKI.md`, `agents/`, `skills/`, `commands/`, and `hooks/` (these are the structural deltas from this project)
- Identify what the reference does that this project does NOT, with focus on the Karpathy LLM Wiki pattern (continuously-self-edited wiki of facts learned from sources, used as the agent's working memory)
- Produce `.qb/improve/improve-2026-05-09-2329/analysis/reference-deltas.md` listing each adoptable pattern with: name, why it matters, files in the reference that demonstrate it, rough effort to port to this project.

When both agents complete, update `state.phase = "prioritize"`.

### Phase 2 — PRIORITIZE

Dispatch in sequence:

**qb-skeptic** — Read both gap reports. Adversarially critique each candidate. Surface assumptions, missing edge cases, scope creep risks. Produce `.qb/improve/improve-2026-05-09-2329/analysis/skeptic-critique.md`.

**qb-pragmatist** — Read all three docs (gaps, deltas, critique). Synthesize into a final ranked backlog of 5-12 improvement items that fit the 6-hour wall-clock cap. Each item gets a short title, rationale, owned files, regression-test requirement, and effort estimate. Produce `.qb/improve/improve-2026-05-09-2329/analysis/BACKLOG.md`.

When done, update `state.phase = "plan"`.

### Phase 3 — PLAN

Read `BACKLOG.md`. Generate `.qb/improve/improve-2026-05-09-2329/PLAN.md` with:
- Phases (numbered, executable in sequence)
- For each phase: goal, owned files, the regression test or audit command that proves it
- Phase order respects dependencies (e.g., a new wiki helper before any skill that uses it)
- Total budgeted at most 4 hours of execute-time (leaves buffer for analyze + wrap)

When done, update `state.phase = "execute"`.

### Phase 4 — EXECUTE

For each phase in PLAN.md:
- Spawn qb-implementer (TDD-first, owned files only)
- After implementation: spawn qb-validator. If FAIL, return to implementer with the specific failure. After 3 failed attempts on the same phase, mark it BLOCKED and continue.
- On PASS: auto-commit with message `feat(qb-improve/<phase-id>): <phase title>` and ntfy
- Check wall-clock cap before each phase; if over budget, halt and note in state.

When all phases done OR cap hit, update `state.phase = "wrap"`.

### Phase 5 — WRAP

Generate `IMPROVEMENT-MORNING.md` at the project root with:
- Run summary: phases completed, phases blocked, wall-clock used
- Before/after capability comparison: what the vault workflow could/couldn't do before this run vs. now
- Files changed (high-level — skills added, helpers added, tests added)
- Remaining gaps (input for round N+1)
- Recommended next: e.g., `/qb-improve --reference <other-path>` or specific requirements

Output the literal completion signal: `QB_IMPROVE_COMPLETE`

## Halt conditions

- Wall-clock cap hit (compare `state.start_time` to now; halt at 6 hours)
- Same phase fails validation 3 times → mark BLOCKED, continue to next
- Filesystem corruption or git conflict → halt and request human

## Notes for the ralph loop

- Always update `state.phase` and append to `state.improvement_phases[]` between phases
- Send ntfy at start of each phase via `C:\Users\jerem\Projects\ClaudeOrchestration\quarterback\hooks\ntfy-event.ps1` (set `$env:QB_SANDBOX_ROOT` first)
- Re-read this prompt file each iteration to recover from any context loss
- Per CLAUDE.md `Rule 1`: if anything breaks mid-task, stop and write `REPLANNING:` in state with what changed
