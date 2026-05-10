---
title: "Bases Formula Cookbook"
last_updated: 2026-05-10
---

# Bases Formula Cookbook

Common formula patterns for the Obsidian Bases plugin, gathered from real-world vault use. Each example shows the formula and the expected result. Adapt the field names to your own frontmatter shape.

These snippets assume they live inside the `formulas:` block of a `.base` file, e.g.:

```yaml
formulas:
  recently_modified: 'file.mtime > (now() - duration("7d"))'
```

Reference them in views via `formula.<name>`:

```yaml
views:
  - type: table
    order:
      - file.name
      - formula.recently_modified
```

---

### Files modified in the last 7 days

Surfaces a boolean column flagging notes touched in the last week. Useful for "what did I work on recently?" tables and for filtering daily-note dashboards.

```
file.mtime > (now() - duration("7d"))
```

**Result:** `true` for files modified within the last 7 days, `false` otherwise. Pair with a view-level filter (`'formula.recently_modified == true'`) to hide stale notes entirely.

---

### Conditional column based on a tag

Renders one label when a note carries the `#book` tag and a different label otherwise. The same shape works for any boolean condition driving a per-row display value.

```
if(file.hasTag("book"), "Reading list", if(file.hasTag("article"), "Article", "Other"))
```

**Result:** A string per row — `"Reading list"`, `"Article"`, or `"Other"`. Useful as a `groupBy` property to bucket mixed-source bases.

---

### Count items in a list-valued frontmatter field

Counts the entries in a list property (e.g., a `participants:` array on a meeting note). Returns `0` when the property is missing so the column is always numeric and safe to summarize.

```
if(participants, participants.length, 0)
```

**Result:** An integer count, e.g. `3`. Pair with a column summary of `Sum` to total participants across the visible rows.

---

### Lowercase tag-style string match

Compares two string fields case-insensitively. Frontmatter values that come from human typing (status labels, categories) often differ in capitalization; this pattern normalizes both sides before comparing.

```
status.lower() == "in progress"
```

**Result:** `true` whenever `status` is `"In Progress"`, `"in progress"`, `"IN PROGRESS"`, etc. Combine with `&&` for compound conditions: `'status.lower() == "in progress" && priority >= 2'`.

---

### Frontmatter access with a default

Reads a frontmatter key that may be missing on some notes, falling back to a sentinel string instead of leaving the cell blank or erroring. Use this for any optional field surfaced in a table column.

```
if(author, author, "(unknown)")
```

**Result:** The value of `author` when present, otherwise the literal string `(unknown)`. The same pattern works for nested keys: `'if(meta.owner, meta.owner, "—")'`.

---

### Parent folder name from file path

Extracts the immediate parent folder of a note. Handy for `groupBy` when notes are organized by topical folder (e.g., `sources/youtube/`, `sources/twitter-spaces/`) and you want one row-group per source type.

```
file.folder.split("/").last()
```

**Result:** Just the leaf folder name, e.g. `"youtube"` for a file at `sources/youtube/foo.md`. For the full folder path use `file.folder` directly.

---

### File age in days

Calculates how many whole days have passed since a note was created. Subtracting two dates returns a `Duration`, so we access `.days` to get a number that can be rounded, summed, or filtered numerically.

```
(now() - file.ctime).days.round(0)
```

**Result:** An integer like `42`. Filter with `'formula.age_days > 30'` to find stale notes, or summarize the column with `Average` to spot collections that need refreshing.

---

## External references

- [Obsidian Bases Syntax](https://help.obsidian.md/bases/syntax)
- [Obsidian Bases Functions](https://help.obsidian.md/bases/functions)
- [Obsidian Formulas](https://help.obsidian.md/formulas)
- [`FUNCTIONS_REFERENCE.md`](FUNCTIONS_REFERENCE.md) — full type/function reference for Bases
