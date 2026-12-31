# skillcheck

[![npm](https://img.shields.io/npm/v/%40sagargupta1610%2Fskillcheck?label=npm)](https://www.npmjs.com/package/@sagargupta1610/skillcheck)
[![CI](https://github.com/Sagargupta16/skillcheck/actions/workflows/ci.yml/badge.svg)](https://github.com/Sagargupta16/skillcheck/actions/workflows/ci.yml)
[![GitHub Marketplace](https://img.shields.io/badge/marketplace-skillcheck%20for%20agent%20skills-purple?logo=github)](https://github.com/marketplace/actions/skillcheck-for-agent-skills)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Node >= 22](https://img.shields.io/badge/node-%3E%3D22-brightgreen)](package.json)

A linter for [Agent Skills](https://agentskills.io). It reads a `SKILL.md` and the files next to it, and names the lines that break the spec or that an agent would stumble over.

<p>
<picture>
  <source media="(max-width: 1011px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Sagargupta16/skillcheck/main/docs/readme/install-dark-phone.svg">
  <source media="(max-width: 1011px)" srcset="https://raw.githubusercontent.com/Sagargupta16/skillcheck/main/docs/readme/install-light-phone.svg">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Sagargupta16/skillcheck/main/docs/readme/install-dark.svg">
  <img src="https://raw.githubusercontent.com/Sagargupta16/skillcheck/main/docs/readme/install-light.svg" width="880" alt="In a terminal, npx -y @sagargupta1610/skillcheck lint ./skills reads the skill commit-helper. It prints ERR SC013 name-invalid-chars and ERR SC014 name-dir-mismatch for the name commit_helper, and WARN SC101 broken-relative-reference for the link to references/style.md: 2 errors, 1 warning. In SKILL.md, line 2 becomes name: commit-helper and line 8 links to style.md. The same command now prints ok, 0 errors, 0 warnings.">
</picture>
</p>

```bash
npx -y @sagargupta1610/skillcheck lint ./skills
```

There is nothing to install or set up. It finds every `SKILL.md` below the folder, prints each finding with its rule code, and ends with exit code 1 when there is an error. It needs Node 22 or later. No terminal at hand? Paste a skill into the [playground](https://sagargupta.online/skillcheck/).

**[How it works](#how-it-works) | [Ways to run it](#ways-to-run-it) | [Rules](#rules) | [Configuration](#configuration) | [What it finds in public skills](#what-it-finds-in-public-skills) | [Contribute](#development)**

## How it works

<p>
<picture>
  <source media="(max-width: 1011px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Sagargupta16/skillcheck/main/docs/readme/how-it-works-dark-phone.svg">
  <source media="(max-width: 1011px)" srcset="https://raw.githubusercontent.com/Sagargupta16/skillcheck/main/docs/readme/how-it-works-light-phone.svg">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Sagargupta16/skillcheck/main/docs/readme/how-it-works-dark.svg">
  <img src="https://raw.githubusercontent.com/Sagargupta16/skillcheck/main/docs/readme/how-it-works-light.svg" width="880" alt="One skill, read part by part. The field owner: docs-team is checked by the 21 frontmatter rules and gives SC018 unknown-frontmatter-field, an error: not in the spec, and no known client reads it. The field model: haiku is checked by the 2 client-field rules and gives SC301 extension-field, a warning: not in the spec, but Claude Code reads it. The text passes the 3 body rules. scripts/diff.sh is checked by the 8 rules for links and files and gives SC104 unreferenced-bundled-file, an info. evals/evals.json is checked by the 2 trigger-test rules and gives SC402 evals-advisory, a warning. The count is 1 error, 2 warnings, 1 info, and only the error makes the exit code 1. It runs in the terminal, as a GitHub Action, as a pre-commit hook and in the browser playground.">
</picture>
</p>

1. **It reads the whole skill folder**: the frontmatter and the text of `SKILL.md`, the files that the text links to, `evals/evals.json` when there is one, and the names of the other skills in the tree.
2. **Each part has its own group of rules.** Every rule has a code that never changes, and a finding points at the line that caused it where there is one: the `name:` key, the broken link.
3. **An error is what the spec's own validator rejects.** There are two differences: a field that a known client reads, like `model`, is a warning, because the skill loads there, and an invalid `evals/evals.json` is an error too.
4. **Errors decide the exit code.** 0 is a pass. 1 means findings at or above `--fail-on` (default `error`), more warnings than `--max-warnings`, or an unknown flag or a missing argument. 2 means a wrong flag value, path or config, or no `SKILL.md` found. Info findings never fail a run.

<details>
<summary><b>Why there are two levels</b></summary>

[More than 40 products](https://agentskills.io/clients) load Agent Skills, among them Claude Code, Codex, Gemini CLI, GitHub Copilot, Grok Build (formerly Cursor) and OpenCode. The official reference validator, [skills-ref](https://github.com/agentskills/agentskills/tree/main/skills-ref), is **strict**: an unknown frontmatter field fails. The [guide for clients](https://agentskills.io/client-implementation/adding-skills-support) is **lenient**: warn and load the skill anyway. Claude Code alone [documents 14 frontmatter fields](https://code.claude.com/docs/en/skills#frontmatter-reference) that fail strict validation. skillcheck reports both views:

| Level | Meaning |
| --- | --- |
| **error** | What skills-ref 0.1.0 rejects, with the same messages in the same order, except the fields of known clients. One addition: an invalid `evals/evals.json` (SC401) |
| **warning** | Fields of known clients, and what the reference validator does not check: broken references, hidden unicode, size, portability |
| **info** | Advice; never fails a run |

`--profile lenient` follows the client guide: a name that is too long (SC009), a name that differs from its directory (SC014) and an unknown field (SC018) become warnings. A missing description and broken YAML stay errors.

</details>

<details>
<summary><b>The whole pipeline, from pull request to report</b></summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Sagargupta16/skillcheck/main/docs/diagrams/how-it-works-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/Sagargupta16/skillcheck/main/docs/diagrams/how-it-works-light.svg">
  <img width="880" src="https://raw.githubusercontent.com/Sagargupta16/skillcheck/main/docs/diagrams/how-it-works-light.svg" alt="How skillcheck works. A pull request runs the SkillCheck action; the action, the pre-commit hook and the skillcheck lint command all feed one pipeline in the @sagargupta1610/skillcheck package. It discovers skills (glob, dot directories, config ignore globs) and reads each SKILL.md (SC001, SC020, SC103, SC106). The pure lint core splits the frontmatter (skills-ref split, strict YAML) and runs rules SC0xx to SC3xx in the strict or lenient profile, fed by the rule registry (36 codes, 3 severity tiers) and the extension registry (19 fields, 3 runtimes); the playground on GitHub Pages runs that same core in the browser. The evals check (SC4xx) and the cross-skill and config step (SC105, rule levels, exit 0, 1 or 2) come next. Outputs: the report (pretty, concise, json, sarif), which in --format github becomes inline PR annotations; the job summary with error-count and warning-count; a shields.io badge JSON; and a SARIF 2.1.0 file that an optional upload-sarif step in your workflow sends to GitHub code scanning.">
</picture>

The spec behind the picture is [`docs/diagrams/how-it-works.yaml`](docs/diagrams/how-it-works.yaml), rendered with [orrery](https://github.com/Sagargupta16/orrery).

| Piece | File | Why it is built this way |
| --- | --- | --- |
| Frontmatter splitter | [src/lint/parse.ts](src/lint/parse.ts) | Replicates skills-ref's `split("---", 2)` and strictyaml rules on top of the `yaml` parser, so an error here means the reference validator would fail too |
| Rule registry | [src/lint/registry.ts](src/lint/registry.ts) | One table drives the CLI, SARIF rule metadata and [docs/rules.md](docs/rules.md); CI regenerates the doc and fails on drift |
| Extension registry | [src/extensions.ts](src/extensions.ts) | Per-runtime frontmatter fields with value validators, so `model` warns as Claude Code only instead of a hard SC018 |
| Reference checks | [src/lint/links.ts](src/lint/links.ts) | CommonMark-aware link parsing (titles, angle brackets, fenced code skipped) shared by SC101 to SC103, with the source line of every reference |
| Pure lint core | [src/lint/source.ts](src/lint/source.ts) | Lints SKILL.md text with no filesystem, so the CLI and the [playground](site/) run the same code; a test checks both give identical findings |
| Corpus scan | [scripts/corpus-scan.ts](scripts/corpus-scan.ts) | Clones pinned commits of public skill repos and lints them with the built package, so every number in [docs/corpus.md](docs/corpus.md) is reproducible |
| Output | [src/output/](src/output/) | Repo-relative paths so annotations attach to the PR diff; workflow-command escaping so a hostile SKILL.md cannot inject `::error::` lines |

Picking `SKILL.md` over `skill.md` reads real directory entries rather than `readFile("SKILL.md")`, because case-insensitive filesystems on Windows and macOS would otherwise accept `skill.md` silently. CI runs ubuntu and windows on Node 22 and 24 for that reason.

</details>

## Ways to run it

<details open>
<summary><b>Terminal</b></summary>

```bash
npx -y @sagargupta1610/skillcheck lint ./skills   # no install
pnpm add -D @sagargupta1610/skillcheck            # or as a dev dependency, then: pnpm exec skillcheck lint ./skills
```

The skill from the picture, with a `model` field added, prints this:

```
$ skillcheck lint ./skills

commit_helper  /home/you/project/skills/commit-helper
  WARN [SC301 extension-field] `model` is a client extension (claude-code), not in the Agent Skills spec -- fails strict skills-ref validation
  ERR  [SC013 name-invalid-chars] Skill name 'commit_helper' contains invalid characters. Only letters, digits, and hyphens are allowed.
  ERR  [SC014 name-dir-mismatch] Directory name 'commit-helper' must match skill name 'commit_helper'
  WARN [SC101 broken-relative-reference] referenced file `references/style.md` does not exist in the skill directory

1 skill(s) checked: 2 error(s), 2 warning(s), 0 info
```

All the options:

```bash
skillcheck lint ./my-skill                 # one skill
skillcheck lint ./my-skill/SKILL.md        # or point straight at the file
skillcheck lint ./skills                   # every SKILL.md under a tree
skillcheck lint . --profile lenient        # client-guide severities
skillcheck lint . --format concise         # one line per finding
skillcheck lint . --format json            # machine-readable
skillcheck lint . --format github          # workflow commands, for PR annotations
skillcheck lint . --format sarif           # SARIF 2.1.0 to stdout
skillcheck lint . --sarif report.sarif     # a SARIF file next to any format
skillcheck lint . --badge badge.json       # shields.io endpoint badge (see Status badge)
skillcheck lint . --fail-on warning        # stricter gate: error | warning | never
skillcheck lint . --max-warnings 10        # fail above 10 warnings
skillcheck lint . --ignore-pattern 'fixtures/**' 'vendor/**'

skillcheck eval init ./my-skill            # scaffold evals/evals.json
skillcheck eval check ./my-skill           # validate it
```

`--ignore-pattern` adds to the `ignore` array in `skillcheck.config.json` rather than replacing it. An unrecognized `--profile`, `--format`, `--fail-on` or `--max-warnings` value exits 2 instead of falling back silently, so a typo in a workflow file cannot weaken the gate.

</details>

<details>
<summary><b>GitHub Action</b></summary>

Save this as `.github/workflows/skills.yml`:

```yaml
name: skills
on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read
  security-events: write   # only for the upload step
  actions: read            # the upload step needs it in a private repository

jobs:
  skillcheck:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: Sagargupta16/skillcheck@v0.2.10
        with:
          path: skills/
          fail-on: error
          sarif-file: skillcheck.sarif   # optional

      # optional: send the findings to code scanning
      - uses: github/codeql-action/upload-sarif@v4
        if: ${{ !cancelled() }}   # also when the step above found errors
        with:
          sarif_file: skillcheck.sarif
          category: skillcheck
```

Findings show up as annotations on the lines of the pull request, and the job summary gets a table of them.

| | Names |
| --- | --- |
| Inputs | `path` (default `.`), `fail-on`, `profile`, `sarif-file`, `badge-file` (v0.2.10 or later), `version` |
| Outputs | `error-count`, `warning-count`, `sarif-file` |

The action is listed on the [GitHub Marketplace](https://github.com/marketplace/actions/skillcheck-for-agent-skills). The tag pins `action.yml`; the CLI it runs comes from npm, set by the `version` input (default `latest`). Pin `version` too for fully reproducible CI.

</details>

<details>
<summary><b>pre-commit</b></summary>

```yaml
repos:
  - repo: https://github.com/Sagargupta16/skillcheck
    rev: v0.2.10
    hooks:
      - id: skillcheck
```

The hook runs on staged `SKILL.md` files and stops the commit when one has an error. It uses `language: system` and runs the npm release through `npx`, like the action does, so it needs Node 22+ on PATH. To pin the CLI version, override the entry: `entry: npx --yes @sagargupta1610/skillcheck@0.2.10 lint`.

Another hook runner can call the same command with the paths of the changed `SKILL.md` files.

</details>

<details>
<summary><b>Playground, in the browser</b></summary>

Paste a `SKILL.md` and see the findings as you type: [sagargupta.online/skillcheck](https://sagargupta.online/skillcheck/). It runs the same rule modules as the CLI, bundled for the browser, so nothing is uploaded. Share links carry the skill in the URL hash.

<p>
  <img src="https://raw.githubusercontent.com/Sagargupta16/skillcheck/main/docs/assets/playground-desktop.webp" alt="skillcheck playground on desktop: SKILL.md editor with line markers on the left, findings with severity, rule code and line number on the right" width="640" />
  <img src="https://raw.githubusercontent.com/Sagargupta16/skillcheck/main/docs/assets/playground-phone.webp" alt="skillcheck playground on a phone: editor stacked above the findings" width="180" />
</p>

The playground covers the per-file rules. Checks that need a real directory (SC001, SC020, SC103, SC105, SC106, SC4xx) run in the CLI only.

</details>

<details>
<summary><b>As a library</b></summary>

```js
import { lintSkillDir, lintSkillSource } from "@sagargupta1610/skillcheck";

const result = await lintSkillDir("./skills/commit-helper");
console.log(result.errorCount, result.warningCount, result.findings);

// The same per-file rules on a string, without a file system.
const { findings } = lintSkillSource("---\nname: Commit_Helper\n---\n# Hi\n");
```

ES module with type declarations. `checkEvals` (SC4xx) and `crossSkillFindings` (SC105) are separate calls; `toSarif`, `toBadge`, `RULES` and `KNOWN_EXTENSIONS` are exported as well, see [src/index.ts](src/index.ts).

</details>

<details>
<summary><b>Status badge</b></summary>

`--badge <path>` (or the action's `badge-file` input) writes a [shields.io endpoint](https://shields.io/badges/endpoint-badge) JSON: red with the error count, yellow with the warning count, green `N skills passing` otherwise. Commit it from CI (that job needs `contents: write`) and point shields at the raw file:

```markdown
![skillcheck](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/<owner>/<repo>/main/.github/skillcheck-badge.json)
```

The counts are taken after config overrides, so the badge agrees with the exit code.

</details>

## Rules

36 rules with stable codes (never renumbered or recycled). Every one with its severity, in both profiles: [docs/rules.md](docs/rules.md).

| Range | Category | Examples |
| --- | --- | --- |
| SC0xx | Frontmatter (skills-ref parity) | SC010 name-not-lowercase, SC013 name-invalid-chars, SC018 unknown-frontmatter-field, SC021 unquoted-colon-description |
| SC1xx | Structure + references | SC101 broken-relative-reference, SC105 duplicate-skill-name, SC107 hidden-unicode (Trojan-Source) |
| SC2xx | Body | SC202 body-too-many-lines, SC203 body-too-many-tokens |
| SC3xx | Extensions / portability | SC301 extension-field (per-runtime table), SC302 extension-invalid-value |
| SC4xx | Evals | SC401 evals-invalid, SC402 evals-advisory |

<details>
<summary><b>Details of the parity with skills-ref</b></summary>

- Name validation is Unicode-aware, matching skills-ref exactly: `技能` and `мой-навык` pass, `skill_name` and `НАВЫК` fail.
- NFKC normalization applies to names and directory comparison, so composed and decomposed `café` are the same name.
- The frontmatter splitter replicates skills-ref's `split("---", 2)` semantics, including its known edge case (a literal `---` inside YAML values).
- Strict-YAML semantics are enforced on top of the JS parser: flow collections, tags and duplicate keys are rejected, like `strictyaml`.
- The registry of 19 extension fields knows which of three clients reads each one: Claude Code, Grok Build (the messages still call it `cursor`) and GitHub Copilot. `model` is Claude Code only, `paths` is Claude Code and `cursor`, `globs` is the older `cursor` spelling. It also validates values (`effort: extreme` gives SC302). A field that has left a client's published reference stays registered, so it warns instead of failing, and the message says so.

</details>

## Configuration

Optional `skillcheck.config.json` in your project root:

```json
{
  "rules": {
    "SC104": "off",
    "extension-field": "error"
  },
  "ignore": ["fixtures/**", "**/vendor/**"]
}
```

Codes and kebab-case aliases are interchangeable. Levels are `off`, `info`, `warn` (or `warning`) and `error`, and they apply to every finding, including evals (SC4xx) and cross-skill (SC105) ones. Zero-config works. A config that exists but is unusable (invalid JSON, an unknown rule, an unknown level) exits 2, like a bad flag.

`ignore` takes globs applied during discovery, relative to each path you pass on the command line, so vendored or fixture skills never reach the rules. `node_modules` and `.git` are always excluded.

## Evals (trigger tests)

`skillcheck eval init` scaffolds `evals/evals.json`: prompts that should start the skill, and near misses that should not. The format is a strict superset of Anthropic skill-creator's (anything skill-creator writes, skillcheck validates unchanged) plus a `triggers` array with four classes: explicit, implicit, contextual and negative. `skillcheck lint` validates the file when it is there. Running these tests against real agents is planned for v0.3. Format and fields: [docs/evals.md](docs/evals.md).

## What it finds in public skills

[docs/corpus.md](docs/corpus.md) is skillcheck 0.2.7 run over 2,081 skills in 18 public repositories (Anthropic, OpenAI, Vercel, Hugging Face, Cloudflare, Microsoft, GitHub, Stripe, Trail of Bits and others) on 2026-10-18, each pinned to a commit. `pnpm corpus` regenerates it.

- 877 skills (42.1%) have at least one error under the default strict profile. 833 of those are in one repository, ComposioHQ/awesome-claude-skills, almost all for a non-spec `requires:` field. Without it: 44 of 1,217 skills (3.6%).
- 7 of the 18 repositories ship at least one skill with an error.
- The most common error is SC018 unknown-frontmatter-field (849 skills), then SC013 name-invalid-chars (90) and SC014 name-dir-mismatch (85).
- A full strict pass over all 2,081 skills took a median 4.8 s (2.29 ms per skill) on the machine named in the report.

The scan also tested skillcheck itself. It found that discovery skipped dot directories (`.claude/skills`, `.github/skills`), which hid 261 skills, and that SC101 fired on directory links, `{baseDir}` paths, globs and placeholder text. Both are fixed; on npm, 0.2.10 is the first release with the fix.

## Roadmap

- [x] **v0.1** -- static lint, two-tier severity
- [x] **v0.2** -- skills-ref parity (verified message for message), rule codes, i18n names, structure/reference rules, extension registry with value validation, SARIF 2.1.0, evals scaffold + validation, GitHub Action, profiles, config
- [x] **v0.2.7** -- line-accurate findings, browser playground, corpus scan of 2,081 public skills, shields.io badge, pre-commit hook
- [ ] **v0.3** -- runtime execution: run trigger tests against Claude Code / OpenCode / Codex headlessly in Docker; `--fix` for safe fixes
- [ ] **v1.0** -- public caniuse-style compatibility matrix

## Development

```bash
pnpm install
pnpm check       # lint, types, docs/rules.md, tests and both builds; CI runs the same, then smoke-tests the CLI
pnpm test        # vitest: skills-ref parity, i18n names, reference parsing, workflow-command escaping
pnpm build       # tsup -> dist/*.js, tsc --emitDeclarationOnly -> dist/*.d.ts
pnpm lint        # biome
pnpm docs:rules  # regenerate docs/rules.md from src/lint/registry.ts
pnpm site:build  # playground -> dist-site/
pnpm site:serve  # serve dist-site/ on http://localhost:4173
pnpm corpus      # rebuild, scan the pinned public repos, rewrite docs/corpus.md
node dist/cli.js lint fixtures/valid-skill
python scripts/build_pictures.py   # redraw docs/readme/*.svg from the rule registry
```

Contributions welcome -- see [CONTRIBUTING.md](CONTRIBUTING.md).

## More AI Developer Tools

| Repo | What it is |
| --- | --- |
| [agent-recipes](https://github.com/Sagargupta16/agent-recipes) | Copy-paste recipes for AI coding agents (Claude Code, Codex, Grok Build, GitHub Copilot): task prompts as skills, subagents, hooks and MCP configs |
| [claude-skills](https://github.com/Sagargupta16/claude-skills) | Claude Code plugin marketplace with skills for FARM stack, open source contributions, repo maintenance and portfolio management |
| [mcp-toolkit](https://github.com/Sagargupta16/mcp-toolkit) | TypeScript middleware toolkit for MCP servers: authentication, caching, rate limiting, CORS, logging (beta) |
| [claude-cost-optimizer](https://github.com/Sagargupta16/claude-cost-optimizer) | One command that grades a Claude Code setup and prices its usage, with a cost-mode skill and sourced guides |

## License

[MIT](LICENSE)
