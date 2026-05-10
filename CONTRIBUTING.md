# Contributing to obsidian-skills

Thanks for your interest in contributing. This repo is a curated catalog of generally-applicable Agent Skills for working with Obsidian vaults — authoring `.md`, building `.base` views, editing `.canvas` files, scripting against `obsidian-cli`, and similar. Bug fixes, new general-purpose skills, schema/linter improvements, and documentation patches are all welcome. Personal-vault automation (private ingest pipelines, owner-specific dashboards, bespoke workflows) is intentionally out of scope — see the README's "Note on private skills" for the rationale.

## What's a skill?

A "skill" here is a self-contained directory under `skills/` that conforms to the [Agent Skills specification](https://agentskills.io/specification). Each skill lives at `skills/<name>/` and contains, at minimum, a `SKILL.md` whose YAML frontmatter declares the skill's `name` and `description`. The agent loader uses those two fields to register the skill and to decide when to invoke it.

The canonical frontmatter shape — required keys, recommended keys, validation rules, and a copy-pasteable template — lives in [`docs/SKILL_SCHEMA.md`](docs/SKILL_SCHEMA.md). Read that first. The schema is enforced by the linter at [`tools/validate_skill.py`](tools/validate_skill.py), which is the same check that runs in CI on every pull request.

Beyond `SKILL.md`, a skill may include helper scripts (Python preferred), reference markdown documents under a `references/` subfolder, or any other supporting assets the skill's instructions point to. The skill's `SKILL.md` is the entry point; everything else is loaded on demand by the agent following links from it.

## Adding a new skill

1. Create `skills/<your-skill-name>/`. The directory name must be **kebab-case** (lowercase letters, digits, and hyphens only) and should match the `name` field in the frontmatter.
2. Write `skills/<your-skill-name>/SKILL.md` with the required frontmatter per [`docs/SKILL_SCHEMA.md`](docs/SKILL_SCHEMA.md). At minimum: `name` and `description`. Recommended: `license: MIT`, `version: 0.1.0`, and a short `tags` list to aid discovery.
3. If the skill needs helpers, add them under `skills/<your-skill-name>/`. Python is preferred and stdlib-first — only reach for external dependencies when the standard library is genuinely insufficient (mirror the parser-fallback pattern in [`tools/validate_skill.py`](tools/validate_skill.py)).
4. If the skill ships reference docs (long-form examples, lookup tables, feature manuals), put them in `skills/<your-skill-name>/references/` and link them from `SKILL.md` so users actually discover them.
5. Run the linter against your new skill:
   ```sh
   python tools/validate_skill.py skills/<your-skill-name>/SKILL.md
   ```
   It must exit `0` before you open a PR.
6. Add a smoke test in `tests/test_smoke_skills.py`. The structural test (frontmatter parses, required fields present, name matches folder) runs against every skill automatically; if your skill ships executable code, add a functional test that exercises at least the happy path.
7. Update the **Skills in this repo** table in [`README.md`](README.md) with a row for your skill — name (linked to its `SKILL.md`), purpose, and source type — so it's discoverable.
8. Open a pull request. CI ([`.github/workflows/validate-skills.yml`](.github/workflows/validate-skills.yml)) will run the linter and the test suite against your branch.

## Modifying existing skills

- Bump `version` per [semver](https://semver.org/): **patch** (`0.1.0` → `0.1.1`) for fixes, **minor** (`0.1.0` → `0.2.0`) for backward-compatible feature additions, **major** (`0.1.0` → `1.0.0`) for breaking changes to the skill's invocation contract or behavior.
- Update `tags` if the skill's scope shifts so discovery stays accurate.
- If you add anything under `references/`, link to it from `SKILL.md` — un-linked references won't be surfaced to the agent at runtime.
- The linter MUST still pass against the modified `SKILL.md`. Run `python tools/validate_skill.py skills/<name>/SKILL.md` before pushing.
- Run the smoke tests to verify nothing regressed:
   ```sh
   python -m unittest discover -s tests -p "test_*.py"
   ```

## Code style

- **Python**: stdlib-first. Use PyYAML or other dependencies only when the standard library is genuinely insufficient. Match the opportunistic-import / minimal-fallback-parser pattern in [`tools/validate_skill.py`](tools/validate_skill.py) so tools keep working in any Python environment.
- **Markdown**: GitHub-flavored. Use tables for structured data; fence code blocks with language hints (` ```sh `, ` ```python `, ` ```yaml `).
- **Frontmatter**: keys lowercase + snake_case. Lists may be inline (`tags: [a, b, c]`) or block style (`- a` on its own line) — pick one and stay consistent within a single file.
- **Commit messages**: [conventional commits](https://www.conventionalcommits.org/). Format: `<type>(<scope>): <subject>`. Types: `feat`, `fix`, `docs`, `chore`, `test`. Scope is the skill name or component, e.g. `feat(defuddle): add timeout handling` or `fix(validate_skill): handle BOM in frontmatter`.

## PR checklist

- [ ] Linter passes: `python tools/validate_skill.py skills/*/SKILL.md`
- [ ] Tests pass: `python -m unittest discover -s tools -p "test_*.py"` AND `python -m unittest discover -s tests -p "test_*.py"`
- [ ] If new skill: README "Skills in this repo" table updated with a row
- [ ] If new skill: smoke test added in `tests/test_smoke_skills.py`
- [ ] If modifying existing skill: `version` bumped per semver
- [ ] Commit messages follow conventional-commits format
- [ ] No personal/vault-specific code paths or fixtures (this repo is general-purpose)

## License

This repo is [MIT-licensed](LICENSE). Contributions are accepted under the same terms — by opening a PR, you agree your contribution can be redistributed under MIT.

## Out of scope for this repo

The maintainer's personal vault skills (under `~/.claude/skills/` on their machine) are intentionally not part of this repo — they encode personal vault structure, ingestion pipelines for specific source types, and dashboard conventions that don't generalize beyond a single user's setup. If you want a similar pattern for your own vault, see [`references/llm-wiki-pattern.md`](references/llm-wiki-pattern.md) for the navigation-index approach, and `references/ingest-patterns.md` (coming in a later round) for the source-summary pipeline shape.

If you're unsure whether a contribution belongs here or in your own private skill collection, the heuristic is: **does it work for someone whose vault you've never seen?** If yes, it belongs here. If it depends on specific folder names, frontmatter conventions, or entity files in the maintainer's vault, it belongs in a private collection.

## Questions?

Open an issue. PRs are reviewed against the schema, the linter, the smoke tests, and these guidelines — adherence is what makes a PR easy to land.
