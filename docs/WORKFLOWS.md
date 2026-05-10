# Workflows

These workflows compose the public skills in this repo. For each, pick the skills you want, install via the methods in [README](../README.md), then follow the steps.

The five public skills compose well because each owns one concern:

| Skill | Owns |
|-------|------|
| [`defuddle`](../skills/defuddle/SKILL.md) | Web page → clean markdown |
| [`obsidian-markdown`](../skills/obsidian-markdown/SKILL.md) | Obsidian Flavored Markdown authoring |
| [`json-canvas`](../skills/json-canvas/SKILL.md) | `.canvas` files (nodes, edges, groups) |
| [`obsidian-bases`](../skills/obsidian-bases/SKILL.md) | `.base` files (filters, formulas, views) |
| [`obsidian-cli`](../skills/obsidian-cli/SKILL.md) | Driving a running Obsidian vault from the shell |

The pattern is almost always: **one skill produces content, another formats it, and `obsidian-cli` lands it in the vault.**

---

## Workflow 1: Web article → vault note

**When to use:** You read something worth keeping (article, blog post, docs page) and want it in your vault as a properly-tagged source note rather than a browser bookmark you'll forget.

### Steps

1. **Extract clean markdown from the URL with `defuddle`.** This strips nav, ads, and chrome so the note is just the article.

   ```bash
   defuddle parse https://example.com/some-article --md -o /tmp/article.md
   defuddle parse https://example.com/some-article -p title    # capture for frontmatter
   defuddle parse https://example.com/some-article -p domain   # capture for frontmatter
   ```

2. **Wrap the body in canonical Obsidian frontmatter using `obsidian-markdown`.** Decide on your vault's source-note shape, then assemble the file. A typical shape:

   ```markdown
   ---
   title: "How distributed systems fail"
   source_url: https://example.com/some-article
   source_date: 2026-05-09
   captured: 2026-05-10
   tags:
     - source/web
     - topic/distributed-systems
   aliases:
     - Distributed Systems Failure Modes
   ---

   > [!info] Source
   > [example.com/some-article](https://example.com/some-article) · captured 2026-05-10

   <!-- defuddle output goes here -->
   ```

3. **Write the assembled note into the vault with `obsidian-cli`.** Use `path=` to target an exact location and `silent` so it doesn't yank focus.

   ```bash
   obsidian create \
     path="primary/sources/web/2026-05-10-how-distributed-systems-fail.md" \
     content="$(cat /tmp/article-with-frontmatter.md)" \
     silent
   ```

4. **Verify it landed.**

   ```bash
   obsidian read path="primary/sources/web/2026-05-10-how-distributed-systems-fail.md"
   ```

**Expected outcome:** A clean, properly-tagged source note in your vault that participates in graph view, search, and any base that reads `tags: source/web`.

---

## Workflow 2: Visual map of a topic

**When to use:** You want a spatial overview of a concept — a flowchart of how a system works, a map of related notes, or a brainstorm board — and a linear note isn't the right shape.

### Steps

1. **Author the canvas with `json-canvas`.** Each node is a `text`, `file`, `link`, or `group`; edges connect nodes via their IDs. Generate 16-char hex IDs for every node and edge. Save as `topic-map.canvas`:

   ```json
   {
     "nodes": [
       {
         "id": "6f0ad84f44ce9c17",
         "type": "group",
         "x": -50, "y": -50, "width": 1100, "height": 700,
         "label": "Distributed Systems",
         "color": "6"
       },
       {
         "id": "a1b2c3d4e5f67890",
         "type": "text",
         "x": 0, "y": 0, "width": 320, "height": 120,
         "text": "# Failure modes\n\nNetwork partitions, clock skew, partial failure."
       },
       {
         "id": "b2c3d4e5f6789012",
         "type": "file",
         "x": 400, "y": 0, "width": 320, "height": 200,
         "file": "primary/sources/web/2026-05-10-how-distributed-systems-fail.md"
       },
       {
         "id": "c3d4e5f678901234",
         "type": "link",
         "x": 800, "y": 0, "width": 250, "height": 120,
         "url": "https://jepsen.io/"
       }
     ],
     "edges": [
       {
         "id": "0123456789abcdef",
         "fromNode": "a1b2c3d4e5f67890",
         "fromSide": "right",
         "toNode": "b2c3d4e5f6789012",
         "toSide": "left",
         "toEnd": "arrow",
         "label": "see source"
       },
       {
         "id": "fedcba9876543210",
         "fromNode": "b2c3d4e5f6789012",
         "fromSide": "right",
         "toNode": "c3d4e5f678901234",
         "toSide": "left",
         "toEnd": "arrow",
         "label": "evidence"
       }
     ]
   }
   ```

   Validate: every `fromNode`/`toNode` references an existing node ID, every ID is unique, the JSON parses.

2. **Drop the canvas into the vault with `obsidian-cli`.** Use the exact `.canvas` extension — Obsidian routes it to the canvas view automatically.

   ```bash
   obsidian create \
     path="primary/canvases/distributed-systems.canvas" \
     content="$(cat /tmp/topic-map.canvas)" \
     silent overwrite
   ```

3. **Open it.** Either click into it inside Obsidian, or:

   ```bash
   obsidian read path="primary/canvases/distributed-systems.canvas"
   ```

   then click the link the CLI surfaces.

**Expected outcome:** A canvas you can pan around in Obsidian, with a `file` node that previews the source note from Workflow 1 and live external link previews — the spatial counterpart to your linear notes.

---

## Workflow 3: Database-style view of vault content

**When to use:** You have many notes that share a shape (sources, tasks, books, meetings) and want them as a sortable, filterable table or card grid instead of hunting through folders.

### Steps

1. **Make sure your source notes share a property shape using `obsidian-markdown`.** A base can only project columns that actually exist in frontmatter. The notes from Workflow 1 already have `source_url`, `source_date`, `captured`, and `tags` — that's the shape this base will project.

2. **Author the `.base` file with `obsidian-bases`.** This one shows every web source captured in the last 30 days, sorted newest first, with a computed "days ago" column:

   ```yaml
   filters:
     and:
       - file.hasTag("source/web")
       - 'file.ext == "md"'

   formulas:
     days_ago: '(today() - date(captured)).days'

   properties:
     source_url:
       displayName: "URL"
     captured:
       displayName: "Captured"
     formula.days_ago:
       displayName: "Days ago"

   views:
     - type: table
       name: "Recent web sources"
       limit: 50
       filters:
         and:
           - 'date(captured) >= today() - "30d"'
       order:
         - file.name
         - captured
         - formula.days_ago
         - source_url
       summaries:
         formula.days_ago: Average

     - type: cards
       name: "Gallery"
       order:
         - file.name
         - captured
         - source_url
   ```

   Watch the YAML quoting: formulas with double-quoted strings inside must be wrapped in single quotes; date arithmetic returns a Duration so always end with `.days` (or another field) before applying number ops.

3. **Drop the base into the vault with `obsidian-cli`.**

   ```bash
   obsidian create \
     path="primary/bases/web-sources.base" \
     content="$(cat /tmp/web-sources.base)" \
     silent overwrite
   ```

4. **Verify and open.**

   ```bash
   obsidian read path="primary/bases/web-sources.base"
   ```

   Then open it in Obsidian — both the table and cards views should render against the same filtered set.

**Expected outcome:** A live database view of every web source you've captured in the last month, with the table updating itself the next time you run Workflow 1 to capture a new article.

---

## Composing all three

The workflows above are the three legs of a single loop:

1. **Workflow 1** produces a stream of well-shaped source notes.
2. **Workflow 3** queries that stream into views you can scan at a glance.
3. **Workflow 2** lifts a slice of that stream into a spatial map for whichever topic you're actively thinking about.

Each leg uses `obsidian-cli` as the last-mile writer, and the producer skills (`defuddle`, `obsidian-markdown`, `json-canvas`, `obsidian-bases`) stay focused on the format they own. That's the intended grain of this repo.
