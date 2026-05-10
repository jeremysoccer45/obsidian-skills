Agent Skills for use with Obsidian.

These skills follow the [Agent Skills specification](https://agentskills.io/specification) so they can be used by any skills-compatible agent, including Claude Code and Codex CLI.

## Installation

### Marketplace

```
/plugin marketplace add kepano/obsidian-skills
/plugin install obsidian@obsidian-skills
```

### npx skills

```
npx skills add git@github.com:kepano/obsidian-skills.git
```

Instead of ssh, if you prefer to use https:

```
npx skills add https://github.com/kepano/obsidian-skills
```

### Manually

#### Claude Code

Add the contents of this repo to a `/.claude` folder in the root of your Obsidian vault (or whichever folder you're using with Claude Code). See more in the [official Claude Skills documentation](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview).

#### Codex CLI

Copy the `skills/` directory into your Codex skills path (typically `~/.codex/skills`). See the [Agent Skills specification](https://agentskills.io/specification) for the standard skill format.

#### OpenCode

Clone the entire repo into the OpenCode skills directory (`~/.opencode/skills/`):

```sh
git clone https://github.com/kepano/obsidian-skills.git ~/.opencode/skills/obsidian-skills
```

Do not copy only the inner `skills/` folder — clone the full repo so the directory structure is `~/.opencode/skills/obsidian-skills/skills/<skill-name>/SKILL.md`.

OpenCode auto-discovers all `SKILL.md` files under `~/.opencode/skills/`. No changes to `opencode.json` or any config file are needed. Skills become available after restarting OpenCode.

## Skills in this repo

| Skill | Purpose | Source type |
|-------|---------|-------------|
| [`obsidian-markdown`](skills/obsidian-markdown/SKILL.md) | Author Obsidian Flavored Markdown (`.md`) | Obsidian-flavored markdown |
| [`obsidian-bases`](skills/obsidian-bases/SKILL.md) | Build `.base` views, filters, formulas | Obsidian Bases plugin |
| [`json-canvas`](skills/json-canvas/SKILL.md) | Edit `.canvas` nodes, edges, groups | JSON Canvas authoring |
| [`obsidian-cli`](skills/obsidian-cli/SKILL.md) | Drive Obsidian vaults from the CLI | Obsidian CLI commands |
| [`defuddle`](skills/defuddle/SKILL.md) | Strip web clutter into clean markdown | Web pages → markdown |

### Note on private skills

This repo contains general-purpose Obsidian-vault tooling. The maintainer also keeps a separate, personal skill collection under `~/.claude/skills/` for vault-specific workflows (e.g., source ingestion from YouTube/Twitter Spaces, entity reports, weekly digest generation). Those private skills are intentionally out of scope for this public repo — they encode personal vault structure and ingest pipelines that wouldn't generalize. If you're looking for a starting point for your own vault automation, the patterns here plus the [LLM Wiki reference](references/llm-wiki-pattern.md) are the right entry points.
