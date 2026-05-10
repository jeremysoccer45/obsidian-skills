---
title: "QB-IMPROVE — Reference Deltas (claude-obsidian)"
run_id: improve-2026-05-09-2329
reference_url: https://github.com/AgriciDaniel/claude-obsidian
generated_by: comparator
generated_at: 2026-05-09
---

# Reference Deltas — claude-obsidian vs obsidian-skills

## Reference repo summary

The \claude-obsidian\ repository is a fully realized implementation of Andrej Karpathy's LLM Wiki pattern — a persistent, compounding knowledge base where Claude incrementally builds and maintains a Markdown wiki by ingesting sources, extracting entities and concepts, and maintaining cross-references. Unlike RAG (which re-derives answers from raw documents each query), the wiki grows richer with each ingest. It combines Obsidian vault mechanics, multi-agent skills, opt-in "DragonScale Memory" mechanisms (log folding, deterministic addresses, semantic tiling, agenda-controlled autoresearch), and structured session state (hot cache), achieving durable knowledge management at markdown scale.

The current \obsidian-skills\ project is a shared skill library focused on Obsidian-specific capabilities (wikilinks, callouts, bases, canvas), without the wiki-as-knowledge-base architecture.

---

## The Karpathy LLM Wiki pattern (deep dive)

### Core Architecture

The pattern is implemented as a three-layer system:

1. **.raw/** — Immutable source documents (articles, transcripts, PDFs). Never modified by Claude; delta-tracked via \.raw/.manifest.json\ (hash + ingested_at + pages_touched).
2. **wiki/** — Claude-generated knowledge base organized into subdirectories:
   - \wiki/index.md\ — content-oriented catalog (one-liner per page, grouped by domain)
   - \wiki/log.md\ — append-only operation log (\## [YYYY-MM-DD] operation | Title\, parseable via \grep "^## ["\)
   - \wiki/hot.md\ — ~500-word session context cache (Last Updated + Key Recent Facts + Recent Changes + Active Threads), read at SessionStart and updated at session end
   - \wiki/entities/\ — person, org, product, repo pages (from \_templates/entity.md\)
   - \wiki/concepts/\ — idea, pattern, framework pages (from \_templates/concept.md\)
   - \wiki/sources/\ — source summary pages (from \_templates/source.md\)
   - \wiki/meta/\ — meta-index pages, DragonScale artifacts (folds, tilings, addresses)
   - \wiki/folds/\ — log rollups (opt-in Mechanism 1)
3. **CLAUDE.md + AGENTS.md** — schema that tells Claude (and cross-project access) how to maintain it. AGENTS.md lists all skills, bootstrap order, and multi-agent discovery conventions.

### Frontmatter Convention

All wiki pages use YAML frontmatter with typed metadata:

\\\yaml
---
type: entity | concept | source | meta | comparison
title: "Page Title"
entity_type: person | org | repo | product | tool
role: ""
source_type: article | paper | transcript | etc
status: seed | developing | mature | evergreen
created: YYYY-MM-DD
updated: YYYY-MM-DD
tags:
  - tag1
related:
  - "[[Related Page]]"
sources:
  - "[[source-page]]"
---
\\\

### Write Triggers and Hooks

**Ingest workflow** (\skills/wiki-ingest/SKILL.md\):
1. Check \.raw/.manifest.json\ for delta (hash match = skip, else proceed)
2. Read source completely
3. Read \wiki/index.md\ + \wiki/hot.md\ for context
4. Create \wiki/sources/[slug].md\ with source summary
5. For each entity/concept: update or create wiki pages
6. Update indices and flag contradictions
7. Record manifest with hash, ingested_at, pages_created/updated
8. Return summary

**Hook integration** (\hooks/hooks.json\):
- **SessionStart**: Load \wiki/hot.md\ via \cat wiki/hot.md\ + prompt for context restoration
- **PostCompact**: Re-load hot.md after context compaction (hook context doesn't survive compaction)
- **PostToolUse**: Auto-commit wiki/ and .raw/ changes after Write/Edit
- **Stop**: Prompt user to update \wiki/hot.md\ with session summary (overwrite completely; it's a cache)

### Manifest Format

\.raw/.manifest.json\ tracks ingestion delta:

\\\json
{
  "sources": {
    ".raw/articles/article-slug.md": {
      "hash": "abc123",
      "ingested_at": "2026-04-08",
      "pages_created": ["wiki/sources/article-slug.md"],
      "pages_updated": ["wiki/index.md"]
    }
  }
}
\\\

---

## Adoptable patterns (ranked by payoff)

### High payoff

- **The Hot Cache pattern** — \wiki/hot.md\ is the killer feature. A 500-word session context file (Last Updated + Key Recent Facts + Recent Changes + Active Threads) that's read at SessionStart and PostCompaction, written at session end. It survives context compaction (only CLAUDE.md does). Hooks handle all I/O. This is what turns a skill library into a compounding knowledge system.
  - **Effort**: S (4 hook definitions + hot.md template)
  - **Files**: \hooks/hooks.json\, \hooks/README.md\, \wiki/hot.md\ (example)
  - **Risk**: Hook STDOUT capture is known broken in some Claude Code versions (anthropics/claude-code#10875); fallback is to copy hooks into user's \~/.claude/settings.json\.

- **The Three-Layer Architecture** — \.raw/\ (immutable sources, human-curated) + \wiki/\ (Claude-owned knowledge) + CLAUDE.md/AGENTS.md (schema). Clean separation of concerns. Sources never modified. Wiki is LLM-maintained. Schema is human-read by LLM. This is the foundational invariant.
  - **Effort**: M (restructure project root, add directories, update CLAUDE.md, create AGENTS.md)
  - **Files**: CLAUDE.md (vault section), AGENTS.md (new), wiki/entities/, wiki/concepts/, wiki/sources/, wiki/meta/
  - **Payoff**: High. Opens door to all downstream patterns.

- **The Manifest Delta-Tracking System** — \.raw/.manifest.json\ with hash + ingested_at + pages_created/updated prevents re-processing unchanged sources. Implemented in \skills/wiki-ingest/SKILL.md\ under "Delta Tracking" section.
  - **Effort**: S (\md5sum\ or \sha256sum\, read/write JSON, skip if hash matches)
  - **Files**: \skills/wiki-ingest/SKILL.md\ (reference)
  - **Payoff**: Medium-high (scales ingest, avoids redundant processing)

- **The Index + Log Dual-Catalog Pattern** — \wiki/index.md\ (content-oriented, one-liner per page, grouped by domain) + \wiki/log.md\ (append-only chronological, \## [YYYY-MM-DD] operation | Title\ format, parseable via \grep "^## ["\). Enables both fast discovery and audit trail.
  - **Effort**: S (two markdown files, simple conventions)
  - **Files**: \wiki/index.md\, \wiki/log.md\, \wiki/concepts/LLM Wiki Pattern.md\ (explains pattern)
  - **Payoff**: Medium (audit trail + fast discovery)

- **Agent Skills with Explicit Dispatch Patterns** — \gents/wiki-ingest.md\ and \gents/wiki-lint.md\ are full agent specs (frontmatter with model, maxTurns, tools + instructions) designed for parallel sub-agent dispatch. Distinct from skills (which are utilities).
  - **Effort**: M (define agents/<name>.md with agent-level frontmatter, focused job instructions, output format)
  - **Files**: \gents/wiki-ingest.md\, \gents/wiki-lint.md\, \AGENTS.md\
  - **Payoff**: Medium (enables parallelization)

### Medium payoff

- **Templates + Obsidian Templater Integration** — Five frontmatter-first templates (\_templates/entity.md\, \concept.md\, \source.md\, \question.md\, \comparison.md\) using \<% tp.file.title %>\ and \<% tp.date.now() %>\ syntax for Obsidian Templater. Scaffolds page creation so LLMs know the expected shape.
  - **Effort**: S (copy 5 markdown files)
  - **Files**: \_templates/\ (all 5)
  - **Payoff**: Medium (improves consistency; only useful with wiki layer)

- **DragonScale Memory (opt-in mechanisms)** — Four opt-in mechanisms:
  1. **M1 (Log Folding)** — \skills/wiki-fold/\ rolls up log entries into \wiki/folds/\
  2. **M2 (Deterministic Addresses)** — \scripts/allocate-address.sh\ assigns \ddress: c-NNNNNN\ via \.vault-meta/address-counter.txt\
  3. **M3 (Semantic Tiling)** — \scripts/tiling-check.py\ embeds pages via ollama, flags semantic neighbors (>0.80)
  4. **M4 (Agenda-Controlled Autoresearch)** — \scripts/boundary-score.py\ ranks wiki-frontier pages, offers candidates
  - **Effort**: M1 is S; M2 is S; M3 is M (requires ollama); M4 is S
  - **Files**: \skills/wiki-fold/\, \scripts/allocate-address.sh\, \scripts/tiling-check.py\, \scripts/boundary-score.py\, \in/setup-dragonscale.sh\
  - **Payoff**: L (nice-to-have; base wiki works without)

- **Multi-Agent Runtime Discovery** — \AGENTS.md\ + \in/setup-multi-agent.sh\ symlink skills to Codex/OpenCode for auto-discovery. Shows how to make obsidian-skills discoverable across runtimes.
  - **Effort**: S (symlink script, no code changes)
  - **Files**: \AGENTS.md\, \in/setup-multi-agent.sh\
  - **Payoff**: Medium (improves discoverability across runtimes)

### Low payoff / nice-to-have

- **Makefile + Test Harness** — \Makefile\ with DragonScale test targets. Test scripts in \	ests/\. Only needed if adopting DragonScale.
  - **Effort**: M (define test suite)
  - **Files**: \Makefile\, \	ests/\ (3 scripts)
  - **Payoff**: L (only for advanced mechanisms)

- **Bootstrap Scripts** — \in/setup-vault.sh\, \setup-multi-agent.sh\, \setup-dragonscale.sh\. Nice UX, not critical.
  - **Effort**: S (copy and adapt)
  - **Files**: \in/\ (3 scripts)
  - **Payoff**: L (polish)

- **GitHub Workflows + Copilot Instructions** — CI/CD and model hints. Polish.
  - **Effort**: S
  - **Files**: \.github/workflows/\, \.github/copilot-instructions.md\
  - **Payoff**: L

---

## Patterns we have that the reference lacks

- **Cross-Platform Agent Skills Spec Compliance** — Obsidian-skills is explicit about Codex/OpenCode support. Reference is Claude Code + Obsidian centric. Keep our approach.

- **Obsidian Bases + JSON Canvas Skills** — Obsidian-skills has \obsidian-bases/\ and \json-canvas/\ skills, which reference doesn't have. Valuable for structured data and visual graphs. Keep them.

- **Obsidian CLI Skill** — Obsidian-skills has \obsidian-cli/\ for vault ops. Reference doesn't. Keep it.

---

## Patterns that exist in both but differ in implementation

- **Obsidian Markdown Skill** — Both implement OFM syntax. Reference version is dated 2026-04. Consider cherry-picking improvements from reference/skills/obsidian-markdown/SKILL.md.

---

## Implementation Roadmap (if pursuing full adoption)

**Phase 1: Hot Cache** (HIGH PAYOFF)
- Add \hooks/hooks.json\ with SessionStart, PostCompact, Stop
- Create \wiki/hot.md\ template
- Test hook context injection

**Phase 2: Three-Layer Architecture**
- Restructure: add \.raw/\, add \wiki/\ with subdirs
- Update CLAUDE.md, add AGENTS.md

**Phase 3: Ingest + Manifest Delta-Tracking**
- Port \skills/wiki-ingest/SKILL.md\
- Add \.raw/.manifest.json\ delta logic
- Create 5 templates in \_templates/\

**Phase 4: Multi-Agent Ops** (optional)
- Port \gents/wiki-ingest.md\ and \gents/wiki-lint.md\
- Setup Makefile + test targets

**Phase 5: DragonScale** (optional, advanced)
- Port Mechanisms 1-4 if needed for scale
- Requires ollama (M3), Python (M2-M4)

---

## Summary Stats

- **High payoff deltas**: 5 (hot cache, three-layer, manifest, index+log, agent dispatch)
- **Medium payoff deltas**: 3 (templates, dragonscale, multi-agent discovery)
- **Low payoff deltas**: 3 (makefile, bootstrap scripts, github workflows)
- **Patterns we have that reference lacks**: 3
- **Patterns that differ in implementation**: 1

**Total adoptable patterns: 11**

---

## Killer Insight: The Hot Cache

The single most important insight is the **hot cache** (\wiki/hot.md\). It solves the critical problem that context compaction strips hook-injected context. The hot cache is a 500-word file that:
- Lives in git (survives sessions)
- Gets read at SessionStart + PostCompaction
- Gets overwritten at session end with factual summary (Last Updated + Key Facts + Changes + Threads; no journal entries)
- Is maintained entirely by hooks (zero manual burden)

It's **not** RAG or embeddings. It's a simple markdown file the LLM reads and updates. But it's the linchpin that makes persistence work: survives compaction, human-readable, zero infrastructure cost, automatic.

**If we adopt nothing else from claude-obsidian, adopt this.** It's a 4-file change (4 hook definitions) with massive payoff. This is what turns obsidian-skills from a skill library into a compounding knowledge system.