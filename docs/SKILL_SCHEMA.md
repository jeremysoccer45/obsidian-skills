# SKILL.md Frontmatter Schema

Canonical schema for the YAML frontmatter at the top of every `skills/*/SKILL.md` in this repo. Derived from the de-facto shape of the five skills shipped here today: `defuddle`, `obsidian-cli`, `obsidian-bases`, `obsidian-markdown`, `json-canvas`.

## Required fields

Every SKILL.md MUST start with a YAML frontmatter block (`---` fences) containing both fields below. All five existing skills conform.

### `name` (string)

- **Type**: string, kebab-case slug (lowercase letters, digits, hyphens)
- **Constraint**: ≤ 64 characters; should match the parent folder name (`skills/<name>/SKILL.md`)
- **Example**: `obsidian-bases`
- **Why it matters**: This is the stable identifier the skill loader uses to register and invoke the skill. Folder/name drift means the skill cannot be found.

### `description` (string)

- **Type**: string, ≥ 20 characters, written as a prose summary (not a section heading, not a bullet list)
- **Constraint**: Reads as a complete summary describing both *what* the skill does and *when* to use it. Should end with appropriate sentence punctuation (period, exclamation, etc.). Long descriptions are fine — `obsidian-cli`'s is over 400 chars and that is normal — because the agent reads this string to decide whether to invoke the skill.
- **Example**: `"Create and edit Obsidian Bases (.base files) with views, filters, formulas, and summaries. Use when working with .base files, creating database-like views of notes, or when the user mentions Bases, table views, card views, filters, or formulas in Obsidian."`
- **Why it matters**: The agent's skill-selection routing keys off this string. A weak description means the skill never fires when it should, or fires when it shouldn't.

## Recommended fields

None of the five existing skills currently set these. They are recommended for future hardening so consumers can pin versions and license-audit the catalog. Adding them is a non-breaking change.

### `license` (string)

- **Type**: SPDX license identifier
- **Example**: `MIT`, `Apache-2.0`, `CC-BY-4.0`
- **Why it matters**: The repo root carries a `LICENSE` file, but per-skill licensing lets downstream packagers redistribute individual skills with correct attribution.

### `version` (string)

- **Type**: semver string (`MAJOR.MINOR.PATCH`)
- **Example**: `0.1.0`
- **Convention**: New skills SHOULD start at `0.1.0` — the `0.x.y` prefix signals "early, public API may still shift" while still allowing semver discipline (patch for fixes, minor for backward-compatible additions). Promote to `1.0.0` only when the skill's invocation contract is intentionally stable.
- **Why it matters**: Lets the loader detect breaking changes and lets users pin a known-good revision when a skill's behavior changes.

### `tags` (list of strings)

- **Type**: YAML sequence of short kebab-case strings
- **Example**: `[obsidian, markdown, vault]`
- **Why it matters**: Enables filtering and discovery in skill catalogs and registries.

## Canonical template

Copy-paste this block into a new `SKILL.md`:

```yaml
---
name: my-skill-name
description: One sentence on what the skill does. One sentence on when the agent should invoke it. End with a period.
license: MIT
version: 0.1.0
tags: [obsidian, example]
---
```

The `name` and `description` lines are required; the rest are recommended.

## How to validate

A future phase will ship `tools/validate_skill.py` that walks every `skills/*/SKILL.md`, parses its frontmatter, and asserts the rules above. Until then, validate by hand: open each SKILL.md, confirm the `---` fences, confirm `name` matches the folder, confirm `description` reads as a complete summary that mentions both purpose and invocation triggers.

## Compliance reference — current skills

All five skills satisfy the **required** fields and (since round 2 of QB-IMPROVE) all five also set the **recommended** fields: `license: MIT`, `version: 0.1.0`, and per-skill `tags`.

- **`defuddle`** — `name: defuddle` matches folder; description explains the wrapper purpose and the concrete trigger ("when the user provides a URL"), including a clear negative trigger for `.md` URLs.
- **`obsidian-cli`** — `name: obsidian-cli`; description is the longest in the catalog (~470 chars), covering both the read/write surface area and the plugin-development surface, with explicit invocation cues.
- **`obsidian-bases`** — `name: obsidian-bases`; description anchors on the `.base` file extension and lists the user-facing terms (table views, filters, formulas) that should trigger it.
- **`obsidian-markdown`** — `name: obsidian-markdown`; description scopes to Obsidian-flavored extensions and enumerates triggering terms (wikilinks, callouts, frontmatter, embeds).
- **`json-canvas`** — `name: json-canvas`; description anchors on the `.canvas` extension and the visual-canvas use case (mind maps, flowcharts).
