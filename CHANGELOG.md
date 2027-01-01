# Changelog

All notable changes to this project will be documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versioning follows [SemVer](https://semver.org/).

## [Unreleased]

## [0.2.11] - 2027-01-01

### Security

- The `pretty` and `concise` formats and `eval check` printed text from a linted file as it was, so a skill name could send terminal escape sequences or start a GitHub Actions workflow command. Control characters now print as `\xNN`, and a leading `::` prints as `: :`.
- Reading a long or crafted `SKILL.md` no longer takes quadratic time: a body with tens of thousands of links, a link made of slashes, or a long fence run followed by U+2028 each took tens of seconds or more and now finish in about a second.
- `eval init` no longer writes through a dangling `evals/evals.json` symlink.

### Fixed

- A frontmatter field named like an object built-in (`constructor`, `toString`) crashed the whole run and the playground. It is now reported as an unexpected field (SC018).

## [0.2.10] - 2026-10-24

### Security

- SC021's unquoted-colon regex ran in quadratic time on a long `name:` or `description:` line (CodeQL `js/polynomial-redos`): a 20,000-character line took 190 to 400 ms and the time grew with the square of the length. It now matches the value's first character with a class that cannot overlap `\s`, and checks for `": "` with `includes()`, so the same lines take under 1 ms.

### Fixed

- SC021 flagged a correctly quoted value with two or more spaces after the colon (`description:  "Use when: testing"`), because the old regex's `\s+` gave back a space and the quote check then looked at that space. It now looks at the value's first non-space character.

## [0.2.9] - 2026-10-23

### Changed

- README: redrew the "How it works" diagram with orrery 0.12.0, which draws icons at 64 px instead of 48 px. The spec is unchanged.

## [0.2.8] - 2026-10-21

### Changed

- README: the "How it works" Mermaid flowchart is now an architecture diagram drawn with [orrery](https://github.com/Sagargupta16/orrery), in dark and light variants that follow the reader's theme. It keeps every step of the old chart and adds the ways in (the action on a pull request, the pre-commit hook, the CLI, the playground running the pure lint core), the disk-only checks (SC001, SC020, SC103, SC106), the badge JSON and the optional SARIF upload to code scanning. The spec is [docs/diagrams/how-it-works.yaml](docs/diagrams/how-it-works.yaml), with `evidence:` on every node pointing at the code it draws.

## [0.2.7] - 2026-10-18

### Added

- Line-accurate findings. Frontmatter rules point at their key (`name:`, `description:`, the extension field), body rules at the offending line (SC101, SC102, SC107, SC108, SC202), and SC103 at the line inside the referenced file. Every finding used to say line 1, so PR annotations and SARIF alerts landed on the opening `---`.
- Browser playground in `site/`: paste a SKILL.md, get findings as you type, jump to the line, switch profiles, share a link. Built by `pnpm site:build` and deployed to GitHub Pages by `.github/workflows/pages.yml`.
- `lintSkillSource()` (`src/lint/source.ts`), exported from the library: the per-file rules on a string, no filesystem. `lintSkillDir` and the playground both run it, and a test checks they return identical findings.
- Corpus scan: `pnpm corpus` lints every SKILL.md in 18 public skill repositories, pinned in `scripts/corpus.json`, and writes [docs/corpus.md](docs/corpus.md) and `docs/corpus.json`. First run: 2,081 skills, 877 with an error under the strict profile, 7 of 18 repositories affected, median 4.8 s for a full pass.
- `--badge <path>` writes a shields.io endpoint badge JSON, and the action gained a matching `badge-file` input.
- `.pre-commit-hooks.yaml` with a `skillcheck` hook for staged SKILL.md files.
- npm keywords: skill-linter, static-analysis, github-action, sarif, pre-commit.

### Fixed

- Directory discovery skipped dot directories, so `skillcheck lint .` found nothing in `.claude/skills`, `.github/skills` or openai/skills' `.curated`, and the action's default `path: .` missed them too. In the corpus that hid 261 skills, 212 of them in microsoft/skills.
- SC101 false positives found by the corpus scan: links to a bundled directory (`references/workers/`), `{baseDir}/...` paths (SC108 still reports the placeholder, and a missing file behind it still fires), globs (`scripts/*.sh`), placeholders (`references/<name>.md`, `assets/...`, `[Title](URL)`) and dotfiles. Corpus SC101 findings went from 308 in 89 skills to 171 in 48.
- `ParsedSkill.bodyStartLine` was one line too far down.

## [0.2.6] - 2026-10-18

### Fixed

- SC101 and SC102 fired on links inside fenced code blocks, so a skill that shows link syntax in a ```` ```markdown ```` sample failed `--fail-on warning`. Reference extraction in `src/lint/links.ts` now skips fenced blocks (backtick and tilde, CRLF included), which also covers the SC103 chain walk.
- Overlapping or repeated path arguments (`skills skills/a`, `x ./x`) linted the same skill twice and raised a false SC105 duplicate-skill-name warning. Every discovered skill directory is now resolved to an absolute path before deduping.
- `skillcheck.config.json` overrides never reached SC105 or the evals findings (SC401, SC402): they were applied inside `lintSkillDir`, before either ran. The CLI now applies overrides last, to every finding.
- A `skillcheck.config.json` that failed to parse was silently ignored, dropping every override and ignore glob, and an unknown level such as `"warnn"` produced findings no counter saw, so they never gated CI. Invalid JSON, a non-object config, an unknown rule and an unknown level now exit 2. `warning` is accepted as a spelling of `warn`.
- The job-summary table escaped `|` without escaping `\` first, so a message ending in a backslash could still split a cell (CodeQL `js/incomplete-sanitization`). Skill names in that table are escaped too.

### Security

- `brace-expansion` override raised to `>=5.0.12` (GHSA-6j4f-fj2g-mc7p, GHSA-qhr7-859c-m2p7, GHSA-q2hr-2g5m-vwhr; reached through `glob` at runtime), and `source-map-js` pinned to `>=1.2.2` (GHSA-68fv-2mgg-jv7q, dev only). `pnpm audit` is clean.
- CI workflow declares `permissions: contents: read` instead of inheriting the repository default token scope (CodeQL `actions/missing-workflow-permissions`).

### Changed

- Dependencies: tsup 9.0.0, zod 4.6.7, yaml 2.9.1, Biome 2.5.15, vitest 5.0.5, @types/node 26.6.5, pnpm 12.14.0. `biome.json` migrated from the deprecated `recommended` flag to `preset`.
- README: GitHub Marketplace badge, the action example pinned to the latest release (v0.2.5, was v0.2.2), a "How it works" section with a pipeline diagram, and the config level rules.

## [0.2.5] - 2026-09-25

First tagged, released and npm-published version after 0.2.2: it also ships the 0.2.3 and 0.2.4 changes below, which were merged but never released on their own.

### Changed

- The action's Marketplace display name is now "SkillCheck for Agent Skills": plain "SkillCheck" matches an existing GitHub user, which the Marketplace forbids. The repository, the npm package and `uses: Sagargupta16/skillcheck@<tag>` are unchanged.

### Fixed

- `--format github` emitted an absolute `file=` path, so GitHub could not match the annotation to the pull-request diff and rendered a detached log line instead of an inline comment. Both output formats now share one `repoRelative()` helper.
- `--format github` interpolated raw finding text into the workflow command. A SKILL.md whose YAML parse-error context is itself `::error title=...::` published a second command on the Actions command channel (in scope per SECURITY.md). Message payloads and property values are now escaped per GitHub's workflow-command reference, and the output is always exactly one line per finding. The `GITHUB_STEP_SUMMARY` table also collapses newlines that previously broke the markdown.
- SC101 fired on CommonMark links carrying a title (`[t](references/a.md "Guide")`) or an angle-bracket destination (`[t](<references/a b.md>)`), failing valid skills under `--fail-on warning`. Destination parsing moved to `src/lint/links.ts` and is shared by the SC101 and SC103 extractors, which each carried an identical copy of the bug.
- `background` (Claude Code v2.1.218+, boolean, `context: fork` only) was missing from the extension registry, so a valid forked Claude Code skill got a hard SC018 error. Registry re-verified 2026-09-06 against code.claude.com/docs/en/skills; `display-name`, `default-enabled`, `fallback` and `version` are no longer in that reference and now say so in their SC301 message.
- SC302 rejected the YAML 1.1 boolean spellings Claude Code accepts for extension fields (`yes`/`no`/`on`/`off`/`1`/`0`, any case), so `user-invocable: no` false-flagged. Spec fields keep strict skills-ref parity.
- `--version` and the SARIF `tool.driver.version` reported a hardcoded 0.2.2 that had drifted from package.json. The version is now injected from package.json at build time.
- An unrecognized `--profile`, `--format`, `--fail-on` or `--max-warnings` value was silently coerced instead of failing, so a workflow typo quietly weakened the CI gate (`--fail-on wraning` fell back to errors-only; `--max-warnings abc` produced `NaN` and disabled the ceiling). All four now exit 2.
- A direct `SKILL.md` path resolves to its parent directory, which `action.yml` has always documented its `path` input as accepting. A nonexistent or non-directory path now reports skills-ref's own `Path does not exist:` / `Not a directory:` message instead of `no SKILL.md found under the given paths`.
- Three skills-ref parity gaps: SC018 now renders `Only {sorted(ALLOWED_FIELDS)}` as Python does (brackets and quotes included), the unknown-field check runs before the name and description checks as `validate_metadata()` does, and SC014 prints the raw directory name while still comparing the NFKC-normalized form.

### Added

- `pnpm docs:rules` (`scripts/gen-rules-doc.ts`) generates `docs/rules.md` from the rule registry, the workflow CONTRIBUTING.md has always described. CI regenerates and diffs it, so the table cannot drift.
- [docs/evals.md](docs/evals.md): user-facing reference for the `evals/evals.json` format, including which parts are skill-creator-compatible and what SC401 versus SC402 check.
- Bug-report issue form requiring the offending SKILL.md, the command run, and expected versus actual findings.

### Changed

- CI runs a matrix over ubuntu/windows and node 22/24. Node 22 is the `engines` floor and tsup's target, and Windows behavior is load-bearing for SKILL.md discovery (case-insensitive filesystems) and path normalization.

## [0.2.4] - 2026-09-03

### Changed

- Renovate now extends the shared Sagargupta16 preset (grouped monthly deps PR, first week; immediate security fixes).

## [0.2.3] - 2026-09-02

### Security

- Bump `brace-expansion` 5.0.7 -> 5.0.9 via pnpm override: DoS through unbounded expansion length (GHSA-mh99-v99m-4gvg) and unbounded intermediate arrays (GHSA-rgw5-rvv9-x895)
- Bump `postcss` 8.5.16 -> 8.5.26 via pnpm override: sourceMappingURL path traversal / arbitrary .map file disclosure (GHSA-r28c-9q8g-f849) and its incomplete-fix follow-up (GHSA-fxqj-rqcc-2cmp)
- Bump `esbuild` 0.27.7 -> 0.28.2 via pnpm override: arbitrary file read via dev server on Windows (GHSA-g7r4-m6w7-qqqr)

### Changed

- CI: `actions/setup-node` v7, `pnpm/action-setup` v6, non-major dependency updates (Renovate #4, #5, #8)
- TypeScript 6 -> 7. Declarations now come from `tsc --emitDeclarationOnly` instead of tsup's `dts` option: tsup bundles `rollup-plugin-dts@6.1.1` into its own dist, and that copy reads a compiler internal the native TypeScript 7 port dropped, so the build died on `useCaseSensitiveFileNames`. The plugin is vendored rather than installed, so no dependency bump could fix it. Published types are unchanged -- `dist/index.d.ts` still resolves through the `exports` map.
- Dropped `ignoreDeprecations` from `tsconfig.json`; it only existed to silence the `baseUrl` that tsup's dts rollup injected.

## [0.2.2] - 2026-07-07

### Fixed

- SC103 (deep-reference-chain) was registered and documented but never implemented -- now fires when a referenced bundled .md itself references further bundled files
- `skillcheck.config.json` `ignore` array was declared but never applied -- now feeds discovery, plus a new `--ignore-pattern <glob...>` flag
- `--strict` was a silent no-op -- now warns as deprecated and conflicts loudly with `--profile lenient`

## [0.2.1] - 2026-07-07

### Changed

- Docs: README with badges and terminal demo, CONTRIBUTING.md, SECURITY.md
- CI: auto-publish to npm on GitHub release via OIDC trusted publishing (no stored tokens)

## [0.2.0] - 2026-07-06

### Added

- Stable rule codes (SC0xx frontmatter, SC1xx structure, SC2xx body, SC3xx extensions, SC4xx evals) with kebab-case aliases, interchangeable everywhere
- Exact skills-ref parity: error messages verified verbatim against the reference validator source (including the corrected "are allowed." / period-before-Only messages), check order, and early returns
- Unicode-correct name validation: `\p{L}\p{N}` charset matching Python `str.isalnum()` -- i18n names (Chinese, lowercase Cyrillic) pass, `skill_name` fails; NFKC normalization on names and directory comparison
- Strict-YAML semantics on top of the JS parser: flow collections, tags, and duplicate keys rejected (skills-ref uses strictyaml); split-based frontmatter parsing replicated including the literal-`---` edge case
- 18-field typed extension registry (`src/extensions.ts`) with per-runtime support info; SC302 validates extension values (`effort` enum, boolean fields, etc.)
- Structure rules: SC101 broken-relative-reference, SC102 absolute-path-reference, SC104 unreferenced-bundled-file, SC105 duplicate-skill-name (cross-skill), SC106 non-utf8, SC107 hidden-unicode (Trojan-Source), SC108 legacy {baseDir}
- SC020 lowercase skill.md acceptance (parity with find_skill_md) + warning; SC021 unquoted-colon detection with fix-it suggestion, fires even when parsing failed
- Profiles: `--profile strict` (default, skills-ref parity) / `--profile lenient` (client-guide downgrades for SC009/SC014/SC018)
- SARIF 2.1.0 output (`--format sarif` / `--sarif <path>` sidecar), GitHub-code-scanning-ready (repo-relative forward-slash paths, all rules in tool.driver.rules)
- `skillcheck eval init` / `eval check`: evals/evals.json scaffold + validation -- strict superset of Anthropic skill-creator's format with a 4-class trigger taxonomy (explicit/implicit/contextual/negative)
- Composite GitHub Action (action.yml) with inputs (path, fail-on, profile, sarif-file, version), outputs (error-count, warning-count), env-based injection safety
- `--fail-on error|warning|never`, `--max-warnings N`, `--format concise`, `GITHUB_OUTPUT` counts + `GITHUB_STEP_SUMMARY` report table
- `skillcheck.config.json` rule overrides (off/warn/error/info) by code or alias
- docs/rules.md generated rule reference; fixable metadata tagged per rule (fixes themselves land in v0.3)

### Changed

- Severity model gains `info` tier (advisory, never gates CI)
- Test suite grown to 40 tests: skills-ref message parity, i18n fixtures, NFKC cases, profile downgrades, SARIF shape, evals semantics

## [0.1.0] - 2026-07-06

### Added

- `skillcheck lint` command: static conformance checks for `SKILL.md` against the Agent Skills spec
- Two severity tiers: errors (skills-ref strict parity) and warnings (client-guide lenient parity), with `--strict` to escalate
- 16 rules covering frontmatter parsing, name/description constraints, field types, client extension fields, unknown fields, and body-size recommendations
- Output formats: `pretty`, `json`, `github` (Actions inline annotations)
- Recursive `**/SKILL.md` discovery under a parent directory
- Test suite (vitest) with valid/broken fixtures
