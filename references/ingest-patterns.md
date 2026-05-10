---
title: "Source Ingestion Patterns"
last_updated: 2026-05-10
---

# Source Ingestion Patterns

> A generic guide to building source-ingestion pipelines for an Obsidian (or Obsidian-shaped) knowledge vault. Companion to [`llm-wiki-pattern.md`](llm-wiki-pattern.md): that doc explains the working-memory layer; this doc explains how external sources flow INTO the vault in the first place.

## Why structured ingestion

If you let every source type grow its own ad-hoc summary shape, you end up with a vault where a YouTube note has `speaker:` but a podcast note has `host:`, where one web-article summary has a TL;DR section and another buries the takeaways in prose, and where the same person is `[[Jane Doe]]` in one file and `[[Jane S. Doe]]` in the next. Each note is individually fine. The collection is unqueryable. The whole point of putting things in a vault — that you can cross-reference, filter, and surface — quietly stops working.

Structured ingestion fixes this by enforcing one shape across every source type. Every summary lands with the same frontmatter keys, the same canonical entity wikilinks, the same folder convention. The cost is a one-time decision about your shape. The payoff is that any Dataview query, any Obsidian Base, any cross-source synthesis you ask an LLM to do, can treat the entire vault as one queryable surface instead of N disjoint piles.

This repo focuses on generally-applicable Obsidian-vault tooling (see the [README's note on private vs public skills](../README.md#note-on-private-skills)). The shape described below is the one the public skills (`defuddle`, `obsidian-cli`, `obsidian-markdown`) compose toward in [`docs/WORKFLOWS.md`](../docs/WORKFLOWS.md). It is deliberately framework-free: any agent that can read/write markdown can implement it.

## The 6-step pipeline

For any source type — YouTube, Twitter Space, web article, podcast, RSS, PDF, anything — the pipeline shape stays the same:

### 1. Fetch

Get the raw input into a form your tooling can act on. URLs become HTML, videos become audio files, RSS feeds become entry lists, PDFs become byte streams. This step is the most source-specific (each provider has its own URL conventions, auth, rate limits) but the **output contract** is uniform: bytes or text on disk that the next step can transcribe or extract from. Treat the fetch step as glue; do not let provider quirks leak into later steps.

### 2. Transcribe / scrape

Convert the raw input to clean text. Audio becomes a transcript via Whisper, Gemini, or another speech-to-text engine. HTML becomes readable markdown via [`defuddle`](../skills/defuddle/SKILL.md) or a similar reader-mode extractor. PDFs become text via OCR or a PDF library. Skip this step entirely if the input is already text (an RSS body, a plain-text email). The output of step 2 is always the same shape: one chunk of clean prose ready for an LLM to read.

### 3. Extract entities

Run an LLM pass — or a deterministic NER pipeline if you trust your domain — to identify the people, companies, tools, places, and products mentioned in the text. The output is a small set of canonical-name lists (`people: [...]`, `companies: [...]`, `tools: [...]`). This is the step that makes the source queryable as part of the entity graph: without it, your summary is just text-in-a-folder; with it, every entity becomes a wikilink target that can be back-followed from the entity's own page.

Be opinionated about canonicalization here — pick `[[Jane Doe]]` over `[[Jane S. Doe]]` once and stick to it. A small "entity alias" lookup table next to your ingest tooling pays for itself within a month.

### 4. Synthesize summary

Make the LLM call that produces the structured summary. Insist on a consistent section layout across source types — TL;DR, key takeaways, action items, open questions, notable quotes. Frontmatter gets populated with the entity lists from step 3 plus the source metadata captured during step 1 (URL, source date, source ID). The summary should be readable on its own without round-tripping back to the raw transcript; that is the whole product of the pipeline.

### 5. Write to vault

Two outputs land at this step:

- The structured summary at `your-vault/sources/<type>/YYYY-MM-DD_slug.md`. This is the curated, queryable artifact.
- The raw transcript or scraped text at `your-vault/raw/<type>/YYYY-MM-DD_slug.md`. This is the immutable forensic record.

Use the same date prefix and slug across both files so they are trivially correlatable. The summary is what your queries hit. The raw is what you reach for when the summary is wrong, when you want to re-summarize with a better model, or when you need a quote you trimmed.

### 6. Maintenance

The graph does not maintain itself. After every ingest, do three small writes:

- Increment the mention count (or create the stub) for every entity wikilink in the summary, at `your-vault/entities/<type>/<Name>.md`.
- Prepend a one-liner to a recents log so the most-recent N ingestions are scannable in one place.
- Append a line to the relevant daily-note dashboard so the day's captures show up in your normal review flow.

This is the step new pipelines almost always skip. It is also the step that, six months in, separates a useful vault from a write-only swamp.

## Frontmatter contract

A "source note" in this pattern has frontmatter that supports cross-source queries. Pick keys once, use them everywhere:

```yaml
title: "Human-readable title"
source_type: <type>             # youtube, twitter-space, web-article, ...
source_id: <provider-id>        # YouTube video ID, Space ID, URL hash
source_url: <canonical-url>
source_date: YYYY-MM-DD         # when the source was published/recorded
ingested_at: <ISO-timestamp>    # when YOU ingested it
last_updated: YYYY-MM-DD        # when the summary was last edited
category: <your-categorization> # MARKET / AI_TECH / etc., your call
people: ["[[Name]]"]            # wikilinks to entity stubs
companies: ["[[Name]]"]
tools: ["[[Name]]"]
tags: [source/<type>, category/<category>, ...]
```

The split between `source_date` and `ingested_at` is load-bearing: the first lets you sort by when something happened in the world, the second by when you noticed it. They diverge often enough (you ingest a year-old talk today) that conflating them costs you. See [`docs/SKILL_SCHEMA.md`](../docs/SKILL_SCHEMA.md) for the parallel argument about frontmatter discipline at the skill-definition layer.

## Raw vs synthesized — the immutability boundary

The `raw/` layer is append-only by convention: you write a transcript once when the source is first ingested, and you do not edit it. The `sources/` layer is overwritable: re-running the pipeline on the same input replaces the summary in place. This split is what lets you re-summarize a year-old podcast with a new model without losing the original transcript — the raw is a forensic record, the summary is a derived artifact you can regenerate. Treat the raw as your backup; treat the summary as your working surface.

## Wikilink hygiene

Extracting entities in step 3 only matters if step 6 actually creates the stub page (or updates an existing one's mention count) at write-time. A summary full of `[[Jane Doe]]` wikilinks that point at non-existent files is worse than no wikilinks at all — it inflates the graph view with dangling nodes and breaks the "click an entity, see every source that mentions them" affordance you built the pipeline for. Every entity referenced in step 3 needs a corresponding write in step 6, even if that write is a one-line stub. See [`llm-wiki-pattern.md`](llm-wiki-pattern.md) for how this composes with the working-memory wiki layer that consumes these stubs at session start.

## Adoption checklist

A one-time setup of 1-2 hours, then incremental as you add new source types:

- [ ] Decide your top-level vault layout: `your-vault/sources/<type>/`, `your-vault/raw/<type>/`, `your-vault/entities/<type>/`. Create the empty folders so writes do not fail on first run.
- [ ] Write a frontmatter template (one file) with the keys above. Every ingest skill copies and fills it; nobody hand-types frontmatter.
- [ ] Write a section-heading template for the summary body (TL;DR, Key Takeaways, Action Items, Open Questions, Notable Quotes). Same template for every source type.
- [ ] Pick your entity-alias source-of-truth (a JSON file, a CSV, a frontmatter convention on the entity stubs themselves). Wire step 3 to consult it.
- [ ] Sketch a minimal ingest helper (one function per source type for steps 1 and 2; one shared function for steps 3, 4, 5, 6). The shared half is where the uniformity comes from — keep it small and resist the urge to per-type-special-case it.
- [ ] Add one source type end-to-end first. Verify the summary renders, the wikilinks resolve, the entity stubs got their mention counts bumped, the daily-note dashboard updated. Only then add the second source type — the second one will reuse 80% of the first.
- [ ] Add a smoke test: re-ingest the same input twice and confirm the summary is overwritten, the raw is untouched, and entity mention counts incremented exactly once (not twice).

## See also

- [`llm-wiki-pattern.md`](llm-wiki-pattern.md) — the working-memory wiki layer this pattern feeds
- [`../docs/WORKFLOWS.md`](../docs/WORKFLOWS.md) — concrete cross-skill workflows in this repo
