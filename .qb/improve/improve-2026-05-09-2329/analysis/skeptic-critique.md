---
title: "QB-IMPROVE — Skeptic Critique"
run_id: improve-2026-05-09-2329
generated_by: qb-skeptic
generated_at: 2026-05-09
---

# Skeptic Critique

## Headline finding — scope confusion at the root of the analysis

**The gap-analyst conflated three distinct surfaces** and treated them as one project:

1. **`obsidian-skills` public repo** (this repo, `C:\Users\jerem\Projects\obsidian-skills\`) — a 5-skill public library: `defuddle`, `json-canvas`, `obsidian-bases`, `obsidian-cli`, `obsidian-markdown`. Confirmed by `graphify-out/GRAPH_REPORT.md` (13 nodes, 4 communities).
2. **User's private vault** at `C:\Users\jerem\Obsidian\Vault\` — where `vault_ingest.py`, `AGENTS.md`, `INDEX.md`, and the SessionStart hook actually live (per MEMORY.md `agent_entry_points.md`).
3. **User's private skill folder** at `C:\Users\jerem\.claude\skills\` — where `summarize-claude-conversation`, `ask-vault`, `entity-report`, `weekly-learnings`, `schedule-meeting`, `summarize-youtube`, `summarize-space`, etc. live (per HANDOFF.md and the available-skills list).

Almost every "missing skill" the analyst flagged **already exists** — just not in this public repo. Before doing anything else, the planner must decide: **is this run improving the public repo, or back-porting private skills into it?** They are different projects with different audiences, license implications, and security surfaces (the private skills hard-code paths to Jeremy's vault).

---

## Items I'd reject outright (and why)

- **Gap "Missing skill: podcast/audio source ingest"** — Already covered by `/obsidian-summarize-youtube`, `/obsidian-summarize-space`, `/transcribe-space`, `/obsidian-summarize-pixel-recording`, `/obsidian-summarize-youtube-notebooklm`. Five existing skills. The analyst missed all of them by not enumerating `~/.claude/skills/`. Rejecting this gap as filed.

- **Gap "No entity-graph query skill for public repo"** — `/obsidian-entity-report` and `/obsidian-ask` exist. If the goal is to publish them publicly, that's a *publishing* decision, not a *building* gap. Reframe or drop.

- **Gap "Missing skill: position/portfolio tracker"** — `/obsidian-stock-talk-update` and `/scan-momentum` exist; this is a Jeremy-specific workflow, not an obsidian-skills concern. This is pure scope creep — it doesn't belong in a public Obsidian skill library at all.

- **Gap "No sentiment/mood tracking for sources"** — Self-flagged as "very low priority — polish feature." Reject. Adds a half-baked NLP dependency for vague payoff.

- **Reference Delta "DragonScale Memory M3 (Semantic Tiling)"** — Requires ollama runtime + embeddings + semantic-neighbor flagging. For a 5-skill public library with 10K-word corpus (per graph report: "Corpus is ~10,165 words — fits in a single context window"), this is laughable over-engineering. Reject outright. M2/M4 are also rejectable; only M1 (log folding) is even arguably useful and only IF the wiki layer is adopted.

- **Reference Delta "Makefile + Test Harness for DragonScale"** — Conditional on adopting DragonScale, which we just rejected. Reject.

---

## Items where the gap is real but the proposed fix is wrong-shape

- **Gap "No shared helper library" / `_lib/`** — The gap is real (entity detection logic IS siloed in vault `vault_ingest.py`), but the proposed fix is wrong. Extracting `vault_ingest.py` into `skills/_lib/` in the **public repo** means publishing private vault primitives that hard-code Jeremy's directory layout, frontmatter conventions, and entity-promotion rules. **Right shape:** Either (a) publish a *minimal generic* `_lib/` with documented extension points (NOT Jeremy's logic), or (b) leave `_lib/` private and document the *interface* in the public repo. Do not copy private code.

- **Gap "Test coverage gap"** — Real, but the proposed fix ("`tests/`, GitHub Actions CI, `skills/*/test-*.sh`") is too broad. Skills are markdown instruction files; what does "unit test" even mean here? Right shape: a SKILL.md *schema validator* (which is gap "No skill CLI linter" — these two gaps should merge). Don't build a test harness without first defining what "passing" means for a markdown skill.

- **Gap "No skill index or README cross-reference"** — Real and cheap. But the proposed fix should ALSO disclose the public/private split — otherwise users see "5 skills" and think that's all of obsidian-skills, when 30+ private skills exist that aren't installable. Right shape: README explicitly delineates "Skills in this repo" vs "Skills referenced but living elsewhere."

- **Reference Delta "Three-Layer Architecture (.raw/ + wiki/ + AGENTS.md)"** — The pattern is sound for a *single-vault* project. For a *public skill library*, restructuring the repo to have `.raw/` and `wiki/` directories makes zero sense — there's no source corpus to ingest. The analyst pattern-matched without checking whether obsidian-skills is the right host. **Right shape:** Adopt this pattern in the user's vault (where `INDEX.md` and `AGENTS.md` already exist per MEMORY.md), not in this repo. The public repo could ship a `references/wiki-pattern.md` doc explaining the architecture for users who want to apply it to their vaults.

- **Reference Delta "Index + Log Dual-Catalog Pattern"** — Same wrong-host problem. The vault already has `INDEX.md`. Adding `wiki/index.md` + `wiki/log.md` to **this repo** catalogs the wrong thing.

- **Reference Delta "Templates (`_templates/`)"** — Useful pattern, but Obsidian Templater syntax (`<% tp.file.title %>`) requires the Templater plugin in a vault. Shipping these in a *skill library* means users must install Templater. Right shape: ship as `references/template-examples.md` showing the schema, not as drop-in `.md` files.

---

## Items with hidden risk / scope creep

- **Gap "Missing source type: RSS/feeds"** — Real gap, but RSS ingest needs: feed polling (cron), HTML→markdown conversion (already have `defuddle`), dedup (manifest pattern), and feed-specific metadata. This is at least 4–6h on its own, NOT a casual addition. Effort label missing in gap doc.

- **Gap "Missing ingest skill: GitHub PRs/issues + MCP integration"** — Hidden dependency on `gh` CLI and on an MCP server config. The vault already has Linear/GitHub references but no skill for it; the analyst didn't check whether the GitHub MCP is even installed for this user. Risk: user has to set up an MCP integration before this skill works, which is invisible setup tax.

- **Gap "Defuddle skill has no timeout handling"** — Real bug. Hidden risk: `defuddle` is published as a community skill (PR #64 just merged a fix). Modifying core behavior may need upstream coordination/review. Don't treat as "small local edit."

- **Gap "JSON Canvas skill lacks diagram-template library"** — Adding templates is easy; *maintaining* them as Obsidian's canvas spec evolves is the hidden cost. Risk: template rot.

- **Reference Delta "Manifest Delta-Tracking System"** — The `vault_ingest.py` already does dedup (per HANDOFF.md: "duplicate prevention"). Adding `.raw/.manifest.json` on top would be a second dedup mechanism. Risk: two sources of truth for "have I seen this source?" Right shape: if anything, formalize what `vault_ingest.py` already does.

- **Reference Delta "Agent Skills with Explicit Dispatch Patterns (`agents/`)"** — Adds a *new concept* (agents vs skills) with its own discovery rules. Risk: cognitive load for users who already learned the skill model. Only justifiable if parallel sub-agent dispatch is a real bottleneck — which it isn't, for a 5-skill library.

- **Reference Delta "Multi-Agent Runtime Discovery (Codex/OpenCode symlinks)"** — Symlinks on Windows (this user's platform) require admin rights or developer mode. Hidden cross-platform risk the comparator didn't flag.

---

## Hot cache pattern specifically — concerns

The comparator called this the "killer insight." It's clever, but it has **four specific problems** for THIS project:

### 1. It collides with existing infrastructure that the comparator missed

Per MEMORY.md `agent_entry_points.md`: **the user already has a SessionStart hook** that injects `INDEX.md + AGENTS.md` from the vault root. Per CLAUDE.md global rules: **the user already has `HANDOFF.md`** as the "source of truth for current session state" and a `/handoff` skill that maintains it. The hot cache pattern reinvents the same wheel with a different filename and lifecycle. Three competing session-state files (`HANDOFF.md`, vault `AGENTS.md`/`INDEX.md`, `wiki/hot.md`) is worse than one.

### 2. Where does it write — vault, repo, or both?

Unanswered. The comparator says `wiki/hot.md`. But:
- If it lives in the **public repo**, it's useless — the repo has no per-session knowledge to cache.
- If it lives in the **vault**, it duplicates `INDEX.md` and the SessionStart hook already does this job.
- If it lives in **both**, you have two hot caches diverging.

The pattern was designed for a *project that IS the wiki*. obsidian-skills is a tooling repo, not a wiki. Wrong host.

### 3. The hook reliability caveat is more serious than disclosed

Comparator notes: "Hook STDOUT capture is known broken in some Claude Code versions (anthropics/claude-code#10875); fallback is to copy hooks into user's `~/.claude/settings.json`." Translation: **the killer feature relies on a known-broken hook mechanism**, with a manual fallback that defeats the "zero manual burden" claim. For an overnight unattended build, "fallback is manual user action" is a build-blocker.

### 4. The "overwrite at session end" semantics are dangerous

If Claude is told to *overwrite* `hot.md` at Stop time and a session ends mid-thought (crash, timeout, tab close), the prior cache is lost or corrupted. There's no append-then-fold safety. `HANDOFF.md` at least gets human review before commit.

**Recommendation:** Do NOT adopt hot.md as the comparator proposes. If session persistence needs improvement, *strengthen* the existing `/handoff` skill — that's the established mechanism the user already trusts.

---

## Sequencing risks

Items that LOOK independent but actually have dependencies:

- **"Skill CLI linter" depends on "Shared property/frontmatter schema"** — You can't lint SKILL.md without first defining the schema. The analyst lists these as separate items; the planner must sequence schema FIRST, linter SECOND.

- **"Test coverage gap" depends on "Skill CLI linter"** — There's nothing to test until you have a validator. Sequence: schema → linter → CI wiring.

- **"Cross-skill example gallery" depends on the README cross-reference + public/private decision** — Examples that reference private skills will be broken for external users. Sequence: decide public/private split → update README → only THEN write workflows.

- **All "ingest skill" items depend on the helper-library decision** — If `_lib/` is built, new ingest skills should consume it. If `_lib/` is rejected, each skill duplicates ingestion logic. Sequence: settle `_lib/` shape → then build any new ingest skill.

- **"Three-layer architecture" + "Templates" + "Index/log" + "Manifest" + "Hot cache" form ONE package, not five independent items** — They are the LLM-Wiki pattern as a whole. Adopting any subset alone gives partial value (often negative). The planner should treat them as a single phase or reject as a unit.

- **"GitHub PRs/issues ingest" depends on MCP setup** — Won't work in unattended overnight build unless the GitHub MCP is verified pre-flight.

- **"Defuddle timeout handling" must coordinate with upstream** — PRs #64 and earlier show this is community-maintained. Don't ship a unilateral change without a PR plan.

---

## Items I'd keep as-is (no critique needed)

These are fine as the analyst proposed (small, self-contained, non-controversial):

- **Skill index in README** — Cheap, useful. Just be honest about public/private split.
- **Migration guide for existing vaults** — Pure docs, low risk.
- **JSON Canvas template-library** — IF accompanied by a maintenance note.
- **Bases formula cookbook** — Pure docs, high utility.
- **Defuddle timeout handling** — Real bug, but route through upstream PR.
- **Cross-skill workflow examples** — Once the public/private split is decided.

---

## Final verdict

Of the 17 gaps + 11 reference deltas (28 candidates):
- **6 reject outright** (already exist as private skills, or pure scope creep, or dependencies on rejected items)
- **6 wrong-shape** (real underlying gap, but proposed fix targets the wrong host or skips required design work)
- **8 risk-flagged** (hidden dependencies, cross-platform issues, upstream coordination, scope explosion)
- **6 keep as-is** (small, self-contained docs/polish)
- **Net buildable for an overnight run: ~8 items** if scoped tightly, NOT 28.

**Single biggest concern:** The analyst and comparator both treated `obsidian-skills` as if it were the user's vault project. It is not. Building "the LLM Wiki pattern" into a public skill library is architecturally mismatched. The overnight planner must either (a) re-target the run at the user's vault repo, or (b) sharply restrict this run to README/docs/linter work and skip the wiki-pattern items entirely. Not deciding this up front guarantees a 6-hour build that produces an unshippable hybrid.
