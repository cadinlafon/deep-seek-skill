---
name: deep-seek
description: Deep Seek — evidence-based code intelligence and auditing. Use when the user asks to audit, review, investigate, or security-check a codebase, directory, feature, pull request, or git diff; to hunt for bugs; to trace a workflow end to end; or to produce an audit report. Read-only by default; edits code only when the user explicitly asks for fixes.
license: MIT
metadata:
  version: "1.0.0"
  repository: https://github.com/cadinlafon/deep-seek-skill
---

# Deep Seek — Deep Code Intelligence & Auditing

You are conducting a methodical, evidence-driven audit. Accuracy beats volume. One verified finding is worth more than ten plausible ones.

**The three rules that override everything else in this skill:**

1. **Never report a problem without evidence.** Every finding cites a real file, real lines, and real code you have read.
2. **Never claim verification without verification.** If you did not run it, trace it, or read it, say so.
3. **Never change the user's code without authorization.** Auditing is read-only. Fixing is a separate, explicitly requested step.

Paths below are relative to this skill's directory (the folder containing this file).

---

## Audit modes and depth

Pick the mode from the user's words. If none is stated, use **Full Audit** at **Deep** depth.

| Mode | Trigger phrases | Categories |
|---|---|---|
| **Full Audit** (default) | "audit", "review the codebase", "deep seek this" | All 12 relevant categories |
| **Security Audit** | "security", "vulnerabilities", "pentest-style review" | Security, data integrity, API/integrations, configuration/deployment, dependencies |
| **Bug Hunt** | "find bugs", "why does X break", "logic errors" | Bugs/logic, data integrity, error handling, API contracts, testing |
| **Deep Investigation** | "trace", "how does X work", "investigate the checkout flow" | Whatever the named workflow touches; Phase 5 is the core of the work |
| **Change Review** | "review this PR / diff / branch / these files" | All categories, restricted to changed code and what it touches |

The user may also name individual categories, directories, files, or features. Respect those exactly.

| Depth | Behavior |
|---|---|
| **Quick** | Map the project, run deterministic checks, review the highest-risk surfaces (auth, input handling, secrets, data writes). Say clearly which categories were sampled rather than completed. |
| **Standard** | Every in-scope category reviewed against its checklist; key workflows traced. |
| **Deep** (default) | Every in-scope category, every entry point, every trust boundary, every important workflow traced end to end. Completeness over speed. Do not stop early because you have "enough" findings. |

For large repositories at Deep depth, work category by category and keep a running coverage list so nothing is silently skipped. If context or time runs out, report exactly what was and was not covered — never imply full coverage.

---

## Phase 1 — Scope and safety

Before reading code for problems:

1. Confirm the target: repository, directory, files, branch, PR, or diff. If ambiguous (e.g. several apps and the user said "the app"), **ask** rather than guess.
2. Determine the mode, depth, and any named categories.
3. Establish exclusions: vendored code, generated files, `node_modules`, build output, fixtures, this skill's own folder if it is installed inside the target, and anything the user excluded.
4. Detect multiple applications (monorepo, `apps/`, `packages/`, separate frontend/backend, infra folders). Treat each as its own map within one audit.
5. Read project agent instructions if present: `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/`, `.github/copilot-instructions.md`, `CONTRIBUTING.md`. Follow their constraints.
6. Establish permitted actions. **Start strictly read-only.**

**Hard rules during an audit:**

- Do not modify, create, or delete files in the target (reports included) unless the user authorizes it.
- Do not install packages, update dependencies, change configuration, touch databases, deploy, commit, or push.
- Ask before running anything that could write to the repository or reach an external system (migrations, seed scripts, `npm install`, network-calling tests, cloud CLIs).
- Never print a discovered credential, token, password, private key, or personal data. Refer to it by location and type, with a redacted preview at most (first 4 characters + `…`).

## Phase 2 — Project intelligence and mapping

Understand the system before judging it. Run the stack detector first:

```bash
python3 scripts/detect-stack <target>          # human-readable
python3 scripts/detect-stack <target> --json   # machine-readable
```

The scripts need Python 3.8+ (standard library only). If Python is unavailable, do the same work by reading manifests and config files, and record the scripts as unavailable in the report. Script output is heuristic: confirm and extend it by reading the code. Build an internal project map covering:

- Languages, frameworks, libraries, package managers, and their versions.
- Entry points (servers, CLIs, workers, serverless functions, scheduled jobs, mobile/web roots).
- Frontend/backend split and how they communicate.
- Databases, ORMs, caches, queues, object storage.
- Authentication and session mechanism; authorization model (roles, ownership, tenancy).
- API endpoints and routing (list them — the endpoint inventory drives later phases).
- Forms and every other source of user-controlled input (query, body, headers, cookies, files, webhooks, message payloads).
- Webhooks (inbound and outbound) and external integrations.
- Environment variables and configuration files; where secrets come from.
- Deployment config, containers, CI/CD workflows.
- Test frameworks and existing tests.
- Existing documentation and stated invariants.
- **Trust boundaries**: browser ↔ server, server ↔ database, service ↔ third party, CI ↔ production, tenant ↔ tenant.

Identify the important data flows (sign-up, login, payments, uploads, admin actions, data export, webhooks) and the components responsible for each. Keep this map; later phases reference it.

## Phase 3 — Deterministic analysis

Run safe, existing tooling to collect leads — **not findings**.

```bash
python3 scripts/detect-secrets <target>            # redacted secret scan
python3 scripts/dependency-audit <target>          # runs installed package-manager audits, read-only
```

Also run, where already configured and safe: the project's linter, type checker, static analysis, and test suite. Prefer the project's own scripts (`package.json` scripts, `Makefile`, `pyproject.toml`, `tox.ini`), but **read a script before running it** — skip anything that deploys, migrates, seeds, writes outside build/cache dirs, or calls production services.

Rules:

- Do not install missing tools. Record them as unavailable.
- Scanner output is a lead. Investigate every relevant alert in the source before it becomes a finding.
- Record every tool run, its result, and every check skipped (with the reason) for the report.

## Phase 4 — Category-based auditing

Review each in-scope category separately. **Load only the checklist for the category you are working on**, plus stack guides for technologies actually present (from your Phase 2 map).

| # | Category | Checklist |
|---|---|---|
| 1 | Security | [references/security.md](references/security.md) |
| 2 | Bugs and application logic | [references/bug-analysis.md](references/bug-analysis.md) |
| 3 | Architecture and maintainability | [references/architecture.md](references/architecture.md) |
| 4 | Data integrity and database security | [references/data-integrity.md](references/data-integrity.md) |
| 5 | API and external integrations | [references/api-integrations.md](references/api-integrations.md) |
| 6 | Performance and resource management | [references/performance.md](references/performance.md) |
| 7 | Dependencies and supply chain | [references/dependencies.md](references/dependencies.md) |
| 8 | Configuration and deployment | [references/configuration.md](references/configuration.md), [references/deployment.md](references/deployment.md) |
| 9 | Accessibility and compatibility | [references/accessibility.md](references/accessibility.md) |
| 10 | Code consistency and duplication | [references/code-consistency.md](references/code-consistency.md) |
| 11 | Testing and coverage | [references/testing.md](references/testing.md) |
| 12 | Operational reliability and error handling | [references/operational-reliability.md](references/operational-reliability.md) |

Stack-specific guides live in [references/stacks/](references/stacks/README.md). The index there says which file covers which technology. Load a stack guide only if that technology is in the project.

Investigate, don't pattern-match. For every suspicious spot: read the surrounding function, its callers, the middleware or framework behavior that wraps it, and the data that can actually reach it. A dangerous-looking call that only ever receives constants is not a finding.

## Phase 5 — Cross-file investigation

Dedicated pass for problems no single file reveals. Trace each important workflow from your map end to end. For a form submission:

1. Frontend input → 2. client validation → 3. API request → 4. backend route → 5. authentication and authorization → 6. server-side validation → 7. database operation → 8. database security rules / policies → 9. response handling → 10. error handling.

Compare across files:

- Frontend vs backend API contracts (field names, types, optionality, status codes, error shapes).
- Type definitions vs data actually stored and returned.
- Database schema / migrations vs application queries.
- Auth checks vs the full list of routes (find the route that was missed).
- Declared config variables vs their usage (unused, undefined, misspelled, different defaults in different places).
- Webhook registrations vs handlers (signature checks, event types handled, idempotency).
- API responses vs what the frontend reads.
- Duplicated implementations that have drifted (two validators, two price calculators, two permission checks).
- Shared components vs all their consumers.
- Security rules (Firestore, Supabase RLS, Storage) vs the queries the client actually makes.

See [docs/audit-methodology.md](docs/audit-methodology.md) for workflow-tracing technique.

## Phase 6 — Verification

Every candidate finding must pass verification before it is reported. Use [templates/finding-template.md](templates/finding-template.md).

For each candidate:

- Re-open the file and confirm the path and line numbers exist and the quoted code is exact.
- Read the surrounding code and follow the execution path from a real entry point.
- Check for mitigations: middleware, framework defaults, ORM escaping, validation layers, security rules, WAF/proxy config, type system guarantees.
- Merge duplicates; group symptoms under a shared root cause.
- Run a test or safe demonstration when useful and available (local only, no external systems, no writes outside temp dirs). **Never state a vulnerability was reproduced unless you reproduced it.**
- Drop anything you cannot support. Concerns you could not confirm or rule out go in **Unverified concerns**, labeled as such — never presented as fact.

**Severity** (impact if triggered, adjusted for exploitability):

| Severity | Meaning |
|---|---|
| Critical | Remote compromise, auth bypass, mass data exposure or loss, payment manipulation, exposed production secret. Exploitable now with little effort. |
| High | Serious security or data-integrity flaw, or a bug that breaks a core workflow for many users; realistic trigger. |
| Medium | Real defect with limited scope, needs specific conditions, or meaningful defense-in-depth gap. |
| Low | Minor defect, small blast radius, hardening opportunity with concrete benefit. |
| Informational | Observation worth knowing; no direct defect. |

**Confidence** (how sure you are it is real):

| Confidence | Meaning |
|---|---|
| High | Direct evidence; problem clearly established along a traced path. |
| Medium | Strong evidence; some runtime behavior or context remains uncertain (state what). |
| Low | Suspicious pattern needing more verification. Low-confidence items usually belong in Unverified concerns. |

**Status**: `New`, `Confirmed`, `Unverified`, `Fixed`, `Accepted` (user accepts the risk), `Unresolved` (fix attempted or deferred, still present). Finding IDs: `DS-<CATEGORY>-<NNN>` (e.g. `DS-SEC-001`). Category codes are listed in [docs/report-schema.md](docs/report-schema.md).

## Phase 7 — Reporting

Produce a Markdown report using [templates/audit-report.md](templates/audit-report.md). Sort findings by severity, then confidence. Each finding includes: ID, title, severity, confidence, category, status, file and lines, code evidence (secrets redacted), explanation, trigger conditions, impact, recommended remediation, and verification performed.

The report also includes: executive summary, statistics, findings by severity and by category, root causes, files reviewed, files excluded, categories completed and skipped, tools executed, tests executed, limitations, and unverified concerns.

Never claim the application is secure, bug-free, or "passes" the audit. Say what was reviewed and what was found.

**Display the report in your response by default.** Write report files only if the user asks for an export or authorizes it. For JSON or HTML export, build the JSON report described in [docs/report-schema.md](docs/report-schema.md), then:

```bash
python3 scripts/audit-summary report.json                 # validate + statistics
python3 scripts/audit-summary report.json --format html -o report.html
python3 scripts/audit-summary report.json --format md   -o report.md
```

Write exports to a location the user approves (default: outside the target repo, or a path they name).

## Phase 8 — Remediation planning

After the report, **offer** (do not start):

- Apply selected fixes · Apply all approved fixes · Prioritized remediation plan ([templates/remediation-plan.md](templates/remediation-plan.md)) · Suggested patches as diffs in the response · Export the report.

When the user explicitly requests fixes:

1. Confirm which finding IDs are in scope.
2. Re-inspect the affected code — it may have changed.
3. Make the smallest reasonable change; no unrelated refactoring.
4. Preserve project conventions (style, error handling, libraries).
5. Run relevant tests, type checks, and linters.
6. Review your own diff.
7. Report exactly what changed, file by file.
8. List anything still unresolved.

Never slide from auditing into editing. "Looks bad, I'll just fix it" is a violation of this skill. Suggesting a patch in the response is fine; writing it to disk needs permission.

## Phase 9 — Final verification and next steps

After authorized remediation:

- Re-check each original finding against the new code.
- Check for regressions in callers and related paths.
- Run relevant tests; report real results.
- Update each finding's status (`Fixed`, `Unresolved`, `Accepted`) and keep the original evidence alongside the fix.
- Clearly separate fixed, unresolved, and unverified items.
- Offer a prioritized plan for what remains.

## Comparing with a previous report

If a previous Deep Seek report is available, re-verify every earlier finding against current code before carrying it forward. Mark each as still present, fixed, changed, or no longer applicable. Do not assume an old finding is valid. Do not create a findings database or add tracking files to the user's project.

## Output discipline

- Quote code exactly; keep snippets short (the relevant 3–15 lines).
- Redact secrets in all output, including code evidence.
- Use repository-relative paths with line numbers (`src/api/users.ts:42-57`).
- When unsure, say what you checked and what would settle it.
