# Deep Seek — Deep Code Intelligence & Auditing

**An evidence-first code auditing skill for AI coding agents.**

Deep Seek turns a coding agent into a methodical auditor: it maps your project, runs safe deterministic checks, reviews twelve categories with dedicated checklists, traces workflows across files, verifies every finding, and reports only what it can prove — with exact files, lines, and code.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Format: Agent Skills](https://img.shields.io/badge/format-Agent%20Skills-6f42c1)
![Scripts: Python 3.8+ stdlib](https://img.shields.io/badge/scripts-Python%203.8%2B%20stdlib-3776ab)

> **Never report a problem without evidence. Never claim verification without verification. Never change a user's code without authorization.**

---

## Contents

- [Key features](#key-features)
- [What makes Deep Seek different](#what-makes-deep-seek-different)
- [Quick start](#quick-start)
- [The nine-phase methodology](#the-nine-phase-methodology)
- [Audit categories](#audit-categories)
- [Audit modes and depth](#audit-modes-and-depth)
- [Supported languages and frameworks](#supported-languages-and-frameworks)
- [Supported coding agents](#supported-coding-agents)
- [Installation](#installation)
- [Usage examples](#usage-examples)
- [Example report](#example-report)
- [Severity, confidence, and status](#severity-confidence-and-status)
- [Read-only and permission model](#read-only-and-permission-model)
- [Remediation workflow](#remediation-workflow)
- [Report export formats](#report-export-formats)
- [Repository structure](#repository-structure)
- [Scripts](#scripts)
- [Limitations and false-positive handling](#limitations-and-false-positive-handling)
- [Contributing](#contributing)
- [Security](#security)
- [License](#license)
- [Roadmap](#roadmap)

## Key features

- **Nine-phase audit process** — scope, mapping, deterministic analysis, category review, cross-file tracing, verification, reporting, remediation planning, final verification.
- **Twelve audit categories**, each with a detailed checklist: what to investigate, why it matters, failure patterns, evidence to collect, how to validate, questions to ask, common false positives, and stack-specific notes.
- **Fourteen stack guides**, loaded only when the technology is present: React/Next.js/Vue/Angular/Svelte, Node/Express/Fastify, Python/Django/Flask/FastAPI, PHP/Laravel, Java/Spring, Go, Rust, Firebase, Supabase, SQL databases, MongoDB/Redis, REST/GraphQL, Docker/GitHub Actions, Cloudflare/Vercel/Netlify/AWS/GCP/Azure.
- **Five audit modes** (Full, Security, Bug Hunt, Deep Investigation, Change Review) and three depths (Quick, Standard, Deep).
- **Verified findings only.** Each finding has an ID, severity, confidence, exact location, code evidence, trigger, impact, remediation, and a record of the verification actually performed.
- **Honest coverage reporting**: files reviewed and excluded, categories completed and skipped, tools and tests run, limitations, and unverified concerns.
- **Read-only by default.** Fixes are a separate step you request explicitly.
- **Portable helper scripts** (Python standard library only): stack detection, redacted secret scanning, dependency auditing with your existing tools, and report validation and rendering.
- **Markdown, HTML, and JSON reports** with equivalent content and a documented JSON schema.

## What makes Deep Seek different

| Typical AI code review | Deep Seek |
|---|---|
| Lists everything that *might* be wrong | Reports only what it verified; the rest goes in a labeled *Unverified concerns* section |
| Pastes scanner output as findings | Treats scanner output as leads and investigates each one in context |
| Reviews files one at a time | Traces workflows end to end and compares contracts across files (frontend ↔ API ↔ DB ↔ security rules) |
| One giant prompt | Modular: loads only the checklist and stack guide needed for the current step |
| "Looks secure!" | Never certifies security; reports scope, coverage, and limitations |
| Starts editing when it sees a problem | Read-only until you ask for specific fixes |
| Prints leaked secrets in the report | Redacts secrets everywhere; the report validator rejects unredacted secrets |

## Quick start

For Claude Code:

```bash
git clone https://github.com/cadinlafon/deep-seek-skill.git ~/.claude/skills/deep-seek
```

Then, in your agent:

```text
Audit this repository with deep-seek.
```

Other agents: see [Installation](#installation).

## The nine-phase methodology

| # | Phase | What happens |
|---|---|---|
| 1 | **Scope and safety** | Confirm target, mode, depth, exclusions, multi-app layout, and project agent instructions. Start read-only. Ask if the target is ambiguous. |
| 2 | **Project intelligence** | Map languages, frameworks, entry points, endpoints, data stores, auth, integrations, config, CI/CD, tests, and trust boundaries. |
| 3 | **Deterministic analysis** | Run safe existing tools: secret scan, dependency audit, linters, type checks, tests. Record what ran and what was skipped. Outputs are leads. |
| 4 | **Category auditing** | Review each category with its checklist plus relevant stack guides. Investigate context, not patterns. |
| 5 | **Cross-file investigation** | Trace workflows (input → validation → API → auth → DB → rules → response → errors). Compare contracts, schemas, configs, and duplicates. |
| 6 | **Verification** | Confirm files and lines exist, follow execution paths, check mitigations, deduplicate, assign severity and confidence, drop unsupported items. |
| 7 | **Reporting** | Comprehensive Markdown report in chat, sorted by severity then confidence. Files only on request. |
| 8 | **Remediation planning** | Offer fixes, plans, patches, or exports. Edit only on explicit request, minimally, then test and review the diff. |
| 9 | **Final verification** | Re-check fixed findings, look for regressions, run tests, update statuses, preserve original evidence. |

Details: [SKILL.md](SKILL.md) · [docs/audit-methodology.md](docs/audit-methodology.md)

## Audit categories

| Code | Category | Checklist |
|---|---|---|
| `SEC` | Security | [security.md](references/security.md) |
| `BUG` | Bugs and application logic | [bug-analysis.md](references/bug-analysis.md) |
| `ARC` | Architecture and maintainability | [architecture.md](references/architecture.md) |
| `DATA` | Data integrity and database security | [data-integrity.md](references/data-integrity.md) |
| `API` | API and external integrations | [api-integrations.md](references/api-integrations.md) |
| `PERF` | Performance and resource management | [performance.md](references/performance.md) |
| `DEP` | Dependencies and supply chain | [dependencies.md](references/dependencies.md) |
| `CFG` | Configuration and deployment | [configuration.md](references/configuration.md), [deployment.md](references/deployment.md) |
| `A11Y` | Accessibility and compatibility | [accessibility.md](references/accessibility.md) |
| `CON` | Code consistency and duplication | [code-consistency.md](references/code-consistency.md) |
| `TEST` | Testing and coverage | [testing.md](references/testing.md) |
| `OPS` | Operational reliability and error handling | [operational-reliability.md](references/operational-reliability.md) |

## Audit modes and depth

| Mode | Focus |
|---|---|
| **Full Audit** *(default)* | All relevant categories |
| **Security Audit** | Security, data integrity, APIs and integrations, configuration and deployment, dependencies |
| **Bug Hunt** | Functional and logical defects, data integrity, error handling, contracts, tests |
| **Deep Investigation** | Trace selected workflows and components end to end |
| **Change Review** | Git diffs, branches, pull requests, or selected files, plus what they touch |

You can also name individual categories, directories, files, or features.

| Depth | Behavior |
|---|---|
| Quick | Map, deterministic checks, and highest-risk surfaces; sampled categories are labeled as sampled |
| Standard | Every in-scope category; key workflows traced |
| **Deep** *(default)* | Every category, entry point, trust boundary, and important workflow; completeness over speed |

## Supported languages and frameworks

The category checklists apply to any language. Stack guides add specific, actionable checks for:

| Area | Technologies |
|---|---|
| Frontend | React, Next.js, Vue, Nuxt, Angular, Svelte, SvelteKit, vanilla JavaScript/TypeScript |
| Backend | Node.js, Express, Fastify, NestJS, Python, Django/DRF, Flask, FastAPI, PHP, Laravel, Java, Spring Boot, Go, Rust (Axum, Actix, Rocket) |
| Data | PostgreSQL, MySQL, SQLite, MongoDB, Redis, Firestore, Supabase, and common ORMs (Prisma, Sequelize, TypeORM, SQLAlchemy, Django ORM, Eloquent, JPA, GORM, SQLx, Diesel) |
| Platforms | Firebase (Auth, Firestore, Storage, Functions, Hosting), Supabase (RLS, Auth, Storage, Edge Functions), Cloudflare Workers/Pages, Vercel, Netlify, AWS, GCP, Azure, Fly.io, Render |
| APIs | REST, GraphQL, webhooks |
| Delivery | Docker, Docker Compose, GitHub Actions, Terraform and other IaC |

`detect-stack` also recognizes Ruby, C#, Kotlin, Swift, Dart, and other ecosystems for mapping; those are audited with the general checklists.

## Supported coding agents

| Agent | How it loads Deep Seek |
|---|---|
| Claude Code | Native Agent Skills (`~/.claude/skills/` or `.claude/skills/`) |
| OpenAI Codex | Native Agent Skills (`~/.agents/skills/` or `.agents/skills/`) |
| Gemini CLI | Native Agent Skills (`~/.gemini/skills/`, `.gemini/skills/`, or `.agents/skills/`) |
| Cursor | Native Agent Skills (`.cursor/skills/`; also reads `.claude/skills/`) |
| GitHub Copilot | Native Agent Skills (`.github/skills/`, `~/.copilot/skills/`) |
| Others via `gh skill install --from-local` | Amp, Cline, Goose, OpenCode, Roo Code, Warp, and more; the installer places it in the agent's directory |
| Agents without skills support | Adapter: reference `SKILL.md` from `AGENTS.md` or the agent's rules file |

Skill locations come from each vendor's documentation (checked December 2026). `git clone` installs and `gh skill install --from-local` (Claude Code and Codex targets) were tested; live sessions in each agent were not. [docs/compatibility.md](docs/compatibility.md) lists exactly what was verified.

## Installation

Clone into your agent's skill directory. The folder must be named `deep-seek`.

Claude Code:

```bash
git clone https://github.com/cadinlafon/deep-seek-skill.git ~/.claude/skills/deep-seek
```

OpenAI Codex:

```bash
git clone https://github.com/cadinlafon/deep-seek-skill.git ~/.agents/skills/deep-seek
```

Gemini CLI:

```bash
git clone https://github.com/cadinlafon/deep-seek-skill.git ~/.gemini/skills/deep-seek
```

Cursor (project scope):

```bash
git clone https://github.com/cadinlafon/deep-seek-skill.git .cursor/skills/deep-seek
```

GitHub Copilot:

```bash
git clone https://github.com/cadinlafon/deep-seek-skill.git ~/.copilot/skills/deep-seek
```

**GitHub CLI installer** (gh 2.90+, `gh skill` is in preview) can place the skill for any agent it supports. It does not find this repository's root-level `SKILL.md` when given the remote repo name, so install from a local clone:

```bash
git clone https://github.com/cadinlafon/deep-seek-skill.git /tmp/deep-seek
```

```bash
gh skill install --from-local /tmp/deep-seek deep-seek --agent claude-code --scope user
```

Swap `claude-code` for `codex`, `gemini-cli`, `cursor`, `github-copilot`, and others (`gh skill install --help` lists them).

**Requirements:** Python 3.8+ for the scripts (standard library only). Full guide, adapters for other agents, updating, and verification: [docs/installation.md](docs/installation.md).

## Usage examples

```text
Audit this repository.
```

```text
Security audit of apps/api, standard depth.
```

```text
Bug hunt in src/billing/. Focus on rounding, retries, and webhook handling.
```

```text
Deep investigation: trace the signup flow from the form to the database rules.
```

```text
Review my staged changes with deep-seek.
```

```text
Fix DS-SEC-001 and DS-DATA-002, then re-verify them.
```

```text
Export the report as HTML and JSON to ~/audits/.
```

More in [docs/usage.md](docs/usage.md).

## Example report

A complete example for a fictional app is in [examples/sample-audit-report.md](examples/sample-audit-report.md), rendered from [examples/sample-audit-report.json](examples/sample-audit-report.json) (HTML version: [examples/sample-audit-report.html](examples/sample-audit-report.html)). One finding looks like this:

````markdown
### DS-SEC-002

**Share route trusts client-supplied ownerId**

| Severity | Confidence | Category | Status |
|---|---|---|---|
| High | High | Security | Confirmed |

**Location:** `src/app/api/share/route.ts:11-24`

**Evidence:**

```ts
const { noteId, ownerId, email } = await req.json();
const admin = createAdminClient(); // service role, bypasses RLS
const { data: note } = await admin
  .from('notes').select('id').eq('id', noteId).eq('owner_id', ownerId).single();
```

**Explanation:** The route bypasses RLS and checks ownership against `ownerId` from the request body instead of the session.

**Trigger conditions:** Any caller POSTs `{noteId, ownerId, email}` with the real owner's ID.

**Impact:** Attacker grants themselves write access to any note.

**Recommended remediation:** Derive the user from the session, return 401 when absent, compare to `note.owner_id`.

**Verification performed:** Traced `ShareDialog.tsx:40` → `POST /api/share` → service-role insert; confirmed the `middleware.ts` matcher does not cover `/api`.
````

## Severity, confidence, and status

**Severity**: how bad it is if real, in this deployment context.

| Level | Meaning |
|---|---|
| Critical | Remote compromise, auth bypass, mass data exposure or loss, payment manipulation, exposed production secret |
| High | Serious security or integrity flaw, or a core workflow broken for many users, with a realistic trigger |
| Medium | Real defect with limited scope or specific preconditions; meaningful defense-in-depth gap |
| Low | Minor defect or hardening with concrete benefit |
| Informational | Worth knowing; no direct defect |

**Confidence**: how sure it is real.

| Level | Meaning |
|---|---|
| High | Direct evidence; the path from trigger to impact is established in code |
| Medium | Strong evidence; a stated piece of runtime behavior or context is uncertain |
| Low | Suspicious pattern needing more verification (usually reported as an unverified concern) |

**Status:** `New` · `Confirmed` · `Unverified` · `Fixed` · `Accepted` (risk accepted) · `Unresolved`.

Finding IDs use `DS-<CATEGORY>-<NNN>`, e.g. `DS-SEC-001`.

## Read-only and permission model

During an audit, Deep Seek will **not**:

- modify, create, or delete files in your project (including report files, unless you ask for an export);
- install, update, or fix packages;
- change configuration, databases, or infrastructure;
- deploy, commit, or push;
- print discovered secrets or personal data (it shows the location, type, and a short redacted preview).

It **asks first** before running anything that could write to the repository or reach external systems (migrations, seed scripts, package installs, tests that call real services). It **reads project scripts before running them** and skips anything that deploys, migrates, or calls production.

The helper scripts are read-only by construction: they read files and run audit commands that read lockfiles. `dependency-audit` will not execute package-manager binaries committed inside the repository (such as a Yarn `yarnPath` release) unless you pass `--allow-repo-tools`, and it never runs `pip` to resolve unpinned requirements.

## Remediation workflow

Fixes start only when you ask, e.g. *"Fix DS-SEC-001 and DS-API-001."* The agent then:

1. Confirms which finding IDs are in scope.
2. Re-inspects the current code.
3. Makes the smallest reasonable change, following project conventions, with no unrelated refactoring.
4. Runs relevant tests, type checks, and linters.
5. Reviews its own diff.
6. Reports exactly what changed, file by file.
7. Re-verifies each finding and updates its status (`Fixed` or `Unresolved`), keeping the original evidence.
8. Lists what remains and offers a prioritized plan ([templates/remediation-plan.md](templates/remediation-plan.md)).

## Report export formats

| Format | How | Good for |
|---|---|---|
| Markdown | Shown in chat by default; `audit-summary report.json --format md -o report.md` | Reading, PR comments, wikis |
| HTML | `audit-summary report.json --format html -o report.html` | Sharing; self-contained, light/dark, print-friendly, all content escaped |
| JSON | The canonical structure; `--format json` adds computed statistics | Tooling, CI, comparing audits over time |

All three carry the same finding information. Schema: [docs/report-schema.md](docs/report-schema.md) and [schemas/audit-report.schema.json](schemas/audit-report.schema.json).

## Repository structure

```
deep-seek-skill/
├── SKILL.md                      # Core operating manual (loaded by agents)
├── README.md
├── LICENSE · CHANGELOG.md · CONTRIBUTING.md · SECURITY.md
├── references/                   # Loaded one category at a time
│   ├── security.md · bug-analysis.md · architecture.md · data-integrity.md
│   ├── api-integrations.md · performance.md · dependencies.md · configuration.md
│   ├── deployment.md · accessibility.md · code-consistency.md · testing.md
│   ├── operational-reliability.md
│   └── stacks/                   # Loaded only when the technology is present
│       ├── README.md (index) · frontend.md · node.md · python.md · php-laravel.md
│       ├── java-spring.md · go.md · rust.md · firebase.md · supabase.md
│       └── sql-databases.md · nosql.md · api-styles.md · containers-ci.md · cloud-edge.md
├── scripts/
│   ├── detect-stack · detect-secrets · dependency-audit · audit-summary
│   └── lib/deepseek_common.py    # Shared helpers (stdlib only)
├── schemas/audit-report.schema.json
├── templates/                    # audit-report.md · finding-template.md · remediation-plan.md
├── examples/                     # sample-audit-report.{json,md,html}
├── docs/                         # installation · usage · audit-methodology · compatibility · report-schema
└── tests/test_deep_seek.py       # Builds fixture projects at runtime
```

## Scripts

All scripts need Python 3.8+ (standard library only) and support `--help` and `--version`. Run them as `python3 scripts/<name>`, or `./scripts/<name>` on macOS/Linux.

### `detect-stack`

Maps languages, frameworks, package managers, platforms, config files, CI workflows, env files (names only, never contents), monorepo structure, and likely entry points.

```bash
python3 scripts/detect-stack [TARGET] [--json] [--max-depth N] [--exclude DIR]
```

Exit codes: `0` done · `2` bad target.

### `detect-secrets`

Pattern- and entropy-based scan for hardcoded credentials. Output is **always redacted** (at most 4 characters plus the length). Results are classified as `likely-secret`, `test-credential`, `public-by-design` (e.g. Firebase web keys, or Supabase anon JWTs: the scanner reads the JWT `role` claim to tell `anon` from `service_role`), `sensitive-file` (`.env`, `*.pem`, `*.tfstate`, service-account JSON…), or `placeholder` (hidden unless `--include-placeholders`). Each result notes whether the file is tracked by git.

```bash
python3 scripts/detect-secrets [TARGET] [--json] [--include-placeholders] [--max-file-size BYTES] [--exclude DIR]
```

Exit codes: `0` nothing alarming · `1` likely secrets or sensitive files found · `2` error.

### `dependency-audit`

Finds lockfiles and runs the matching **already-installed** audit tool: `npm audit --package-lock-only`, `pnpm audit`, `yarn audit` / `yarn npm audit`, `pip-audit --no-deps --disable-pip` (fully pinned requirements only), `cargo audit`, `govulncheck`, `composer audit --locked`, `bundle-audit check`. Missing tools and unsupported ecosystems (Maven/Gradle, Poetry/uv lockfiles) are recorded as skipped checks with reasons. It never installs or fixes anything. Outdated packages (`--outdated`, npm only) are reported separately from vulnerabilities.

```bash
python3 scripts/dependency-audit [TARGET] [--json] [--dry-run] [--offline] [--production-only] [--outdated] [--allow-repo-tools] [--timeout S]
```

Exit codes: `0` audited, none reported · `1` vulnerabilities reported · `2` usage error · `3` nothing could be audited.

### `audit-summary`

Validates a JSON report (required fields, enums, ID format, duplicate IDs, dangling root-cause references, **unredacted secrets**, absolute-security claims), prints statistics, renders Markdown, HTML, or normalized JSON, and compares with a previous report.

```bash
python3 scripts/audit-summary REPORT.json [--format stats|md|html|json] [-o FILE] [--compare PREVIOUS.json] [--strict]
```

```bash
python3 scripts/audit-summary --template
```

Exit codes: `0` valid · `1` validation failed · `2` usage or I/O error.

## Limitations and false-positive handling

**Limitations**

- Deep Seek is a methodology carried out by an AI agent. Results depend on the agent's model, context window, tool access, and time. It can miss real problems.
- It audits what is in the repository. Console-only settings (cloud IAM, dashboard settings, WAF rules, API key restrictions) and runtime behavior are reported as limitations unless you provide them.
- `detect-secrets` scans the working tree, not git history, and recognizes known formats plus high-entropy assignments only.
- `dependency-audit` depends on tools you already have and usually needs network access.
- Live agent sessions were not part of automated testing (see [docs/compatibility.md](docs/compatibility.md)).

**How false positives are kept down**

- Every checklist lists its common false positives (public-by-design keys, parameterized queries that look concatenated, framework auto-escaping, gateway-level auth, and so on).
- Scanner output is never reported directly; each alert is investigated in context.
- Phase 6 requires reachability, mitigation checks, and deduplication; unsupported candidates are dropped.
- Uncertain items are reported as **unverified concerns** with what would confirm them, never as facts.
- Severity is adjusted for reachability and context rather than copied from CVSS.

## Contributing

Contributions that make audits more accurate are welcome, especially new false-positive notes, stack guides, and script improvements with tests. See [CONTRIBUTING.md](CONTRIBUTING.md).

```bash
python3 -m unittest discover -s tests -v
```

## Security

Please report vulnerabilities in Deep Seek's scripts or guidance privately. See [SECURITY.md](SECURITY.md). Never include real secrets in reports or issues.

## License

[MIT](LICENSE) © 2026 Cadin LaFon

## Roadmap

- Stack guides for Ruby on Rails, .NET/ASP.NET Core, Kotlin/Android, Swift/iOS, Flutter, and Elixir/Phoenix.
- Optional SARIF export from the JSON report for code-scanning dashboards.
- Opt-in, read-only git-history secret scanning.
- Workspace-aware dependency attribution for pnpm and Yarn monorepos.
- An evaluation suite of seeded-bug projects to measure precision and recall across agents.
- Tested walkthroughs for each supported agent.
