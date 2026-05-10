# LLM Wiki Pattern

> Reference doc. This pattern is **not** implemented in `obsidian-skills` itself — `obsidian-skills` is a tooling library, not a vault. This page describes the pattern as observed in the [`AgriciDaniel/claude-obsidian`](https://github.com/AgriciDaniel/claude-obsidian) reference repo so you can apply it to **your own vault** if you want compounding session memory.

---

## What this is

The LLM Wiki pattern is a way of giving an LLM agent (Claude Code, Codex, OpenCode, etc.) a **continuously self-edited markdown wiki** that serves as its persistent working memory. The agent ingests sources, distills them into wiki pages, cross-references entities and concepts, and rewrites its own short-term cache at the end of every session. The next session wakes up with the wiki already there. The wiki grows richer every time it is used.

The framing is closest to Andrej Karpathy's "LLM as a learning agent" sketch — the model is not just *querying* a knowledge base, it is *maintaining* one. Unlike stateless vector RAG (which re-derives an answer from raw documents on every query and discards what it learned), a wiki accumulates structure: a person mentioned in three sources gets one entity page that cross-links all three, not three independent retrievals. The model's effort compounds.

The pattern is intentionally low-tech: plain markdown files in a git repo, edited by the agent through normal `Write`/`Edit` tool calls, with a small number of hooks that trigger the right reads and writes at session boundaries. No embeddings infrastructure is required for the base pattern (the reference repo's "DragonScale" semantic-tiling layer is opt-in and explicitly separable).

---

## Three-Layer Architecture

The pattern separates **immutable inputs**, **synthesized knowledge**, and **agent instructions** into three distinct layers. Each layer has one writer and one reader role; mixing them is what causes the pattern to fail.

### `.raw/` — immutable source captures

Source documents land here verbatim: scraped articles, transcripts, PDFs, downloaded papers. The agent **reads** this layer but **never edits** it. A small manifest file (`.raw/.manifest.json`) tracks `hash + ingested_at + pages_touched` per source so the ingest skill can skip unchanged inputs on re-runs.

- **Writer:** humans, scrapers, ingest scripts.
- **Reader:** the agent, during ingest.

### `wiki/` — curated synthesized notes

This is the "what we know now" layer. The agent **owns** it — creates, edits, refactors, contradicts, and supersedes pages here. Sub-folders typically include `entities/` (people, orgs, products), `concepts/` (ideas, patterns), `sources/` (one summary page per ingested source), `meta/` (indexes and audit artifacts), and a top-level `index.md` and `log.md`. Pages use YAML frontmatter (`type`, `status`, `created`, `updated`, `related`, `sources`) so links and indices stay machine-traversable.

- **Writer:** the agent, after every ingest or query.
- **Reader:** the agent (next session), the human (in Obsidian).

### `CLAUDE.md` (or `AGENTS.md`) — project-level working memory

This is the "what to do next time you wake up" layer. It tells the agent the schema of the wiki, the bootstrap order, and the operational conventions (frontmatter format, when to update indices, what counts as a contradiction). It's short, hand-written, and changes rarely.

- **Writer:** the human, deliberately.
- **Reader:** the agent, at session start. (`CLAUDE.md` is one of the very few files that survives context compaction — see Hot Cache below.)

---

## Hot Cache

The hot cache is the single most distinctive piece of the pattern. It is one file (`wiki/hot.md`), capped at roughly 500 words, with four sections:

1. **Last Updated** — timestamp + a one-paragraph "where we left off" summary.
2. **Key Facts** — durable state the next session must know (current versions, active branches, environment quirks).
3. **Recent Changes** — what shipped in the last session or two, in reverse-chronological bullet form.
4. **Active Threads** — open questions, half-finished work, "user has not yet decided X."

**What triggers writes.** A `Stop` hook fires at the end of each Claude response. When `wiki/` has been modified during the session, the hook prompts the agent to rewrite `wiki/hot.md` from scratch (overwrite, not append) with a fresh factual summary in the four-section format. The "cache, not journal" framing is intentional: stale entries get dropped, not preserved.

**What triggers reads.** A `SessionStart` hook injects the file at session bootstrap (matcher: `startup|resume`). A `PostCompact` hook re-injects it after context compaction. Both are necessary: hook-injected context does **not** survive compaction — only `CLAUDE.md` and explicit re-reads do — so the `PostCompact` hook is what keeps the cache effective mid-session.

**Why it matters.** Most "agent memory" schemes break at compaction: a long session compresses, the early-session hook injection is gone, and the agent forgets what it was doing. Pairing `CLAUDE.md` (which always survives) with a hot-cache file that is re-injected on the compaction event gives you cheap, deterministic continuity without embeddings or external infrastructure.

---

## Index + Log Dual Catalog

Two paired files at the wiki root, with **different access patterns**:

- **`wiki/index.md`** — curated, hand- or agent-organized, one-liner per page grouped by domain. This is what the agent (and you) read to find things. It is small, queryable, and updated when pages are added or restructured.
- **`wiki/log.md`** — append-only chronological log of every wiki operation, one entry per line in the format `## [YYYY-MM-DD] operation | Title`. Parseable with `grep "^## ["`. Nothing is ever rewritten here.

The split matters because the two needs are different. Discovery wants curation (index). Forensics wants completeness (log). One file cannot serve both without becoming useless at one of them. The agent reads the index for navigation and the log for "when did we last touch X" or "did we already cover Y."

---

## Adoption checklist

If you want to apply this pattern to **your own vault** (not to `obsidian-skills`), wire up the following:

- [ ] Create the directory layout: `.raw/`, `wiki/`, `wiki/entities/`, `wiki/concepts/`, `wiki/sources/`, `wiki/meta/`.
- [ ] Create `wiki/hot.md` with the four canonical sections (Last Updated / Key Facts / Recent Changes / Active Threads). Seed with a one-line "vault initialized" entry so the file is non-empty on day one.
- [ ] Create `wiki/index.md` (curated, grouped) and `wiki/log.md` (append-only).
- [ ] Add a `CLAUDE.md` (or `AGENTS.md`) at the vault root describing the schema, the frontmatter convention, and the read/write contract for each layer.
- [ ] Register a **`SessionStart`** hook that runs `cat wiki/hot.md` (matcher `startup|resume`). The command form is the canonical safety check; pair with a prompt-form hook that tells the agent to silently absorb the context.
- [ ] Register a **`PostCompact`** hook that re-reads `wiki/hot.md`. This is the one most people forget. Without it, compaction silently strips your hot cache.
- [ ] Register a **`Stop`** hook that detects `wiki/` changes (`git diff --name-only HEAD | grep -q '^wiki/'`) and prompts the agent to rewrite `hot.md` in the canonical format, overwriting completely.
- [ ] Optional but recommended: a **`PostToolUse`** hook on `Write|Edit` that auto-commits `wiki/` and `.raw/` so every change is recoverable from git.
- [ ] Add a **manual fallback skill** (e.g. `/refresh-cache`) that re-reads `hot.md` on demand. You will need it the first time a hook silently fails (see Risks).
- [ ] Define an ingest skill (one per source type, or a single dispatcher) that follows the canonical flow: check manifest delta, read source, read `index.md` + `hot.md` for context, write a `wiki/sources/<slug>.md`, update or create entity/concept pages, update indices, append to log, record manifest hash.

---

## Risks and Caveats

This pattern is appealing but not free. Adopt with eyes open.

- **Hook STDOUT bug — `anthropics/claude-code#10875`.** Plugin-level hook STDOUT is not always captured reliably across Claude Code versions. The `Stop`-hook output that should prompt the agent to update `hot.md` may simply be dropped. The reference repo documents this and suggests two workarounds: (1) copy the hook config out of the plugin and into the user-level `~/.claude/settings.json` (where STDOUT capture is more reliable), and (2) maintain a manual `/refresh-cache` style command so a degraded hook does not silently leave you with a stale cache. Treat issue 10875 as live — test for it in your version of Claude Code before relying on the cache.

- **Overwrite-on-stop is dangerous.** The `Stop` hook tells the agent to *overwrite* `hot.md` with the latest summary. This is intentional ("cache, not journal") but it means a session that ends in a bad state — crash, timeout, the agent confused about what just happened — can corrupt the cache by overwriting good content with confused content. **Mitigation: keep the wiki under git** and ensure the `PostToolUse` auto-commit is wired up. A bad `hot.md` is then one `git checkout HEAD~1 -- wiki/hot.md` away from recovery. Without git tracking, this pattern is fragile.

- **Host collision — pick one session-state file.** If you already have a `HANDOFF.md` workflow or a `/handoff` skill that maintains session state, **do not also adopt the hot-cache pattern.** The two will fight: `HANDOFF.md` and `hot.md` will hold overlapping-but-divergent versions of "what just happened," and you will not know which one the agent actually read at session start. Pick one mechanism per project. (For Jeremy specifically: the existing `/handoff` skill plus vault `INDEX.md`/`AGENTS.md` already cover this surface — adding `hot.md` would be a third competing source of truth, not a fourth helpful one.)

- **Manual fallback is not optional.** The pattern degrades gracefully **only if** you also ship a manual command (e.g. `/refresh-cache`, or just "read `wiki/hot.md` and summarize"). Without it, the day a hook misfires is the day you discover the agent has been operating cache-less for an hour. Treat the manual command as part of the pattern, not as a backup.

- **The pattern wants a vault, not a tooling repo.** The wiki layer presupposes that the project *has a knowledge corpus to compound*. A skill library, a CLI, or a stateless web app does not. Apply this pattern to your notes vault, your research project, or your long-running investigation — not to your tooling repo, where it will accumulate empty pages and add ceremony without payoff.

---

## Where this came from

This document summarizes the LLM Wiki pattern as observed in the public reference repo at:

**https://github.com/AgriciDaniel/claude-obsidian**

That repo is the canonical implementation — it ships the hooks, the templates, the ingest skill, the index/log convention, and the optional "DragonScale Memory" mechanisms (log folding, deterministic addresses, semantic tiling, agenda-controlled autoresearch) that this doc deliberately omits. If you want to adopt the pattern in earnest, read that repo's `WIKI.md`, `CLAUDE.md`, `hooks/hooks.json`, and `wiki/hot.md` directly — they are the source of truth.

This doc is a **summary and adoption guide**, not a claim of authorship. The pattern, the file shapes, the hook events, and the four-section hot-cache format are the reference repo's design. The contribution here is the cross-walk: explaining the pattern to a reader of `obsidian-skills` and flagging the specific risks (issue 10875, overwrite semantics, host-collision) that matter when you go to wire it up yourself.
