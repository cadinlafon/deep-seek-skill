# Usage

Talk to your agent normally. Deep Seek activates when you ask for an audit, review, investigation, or bug hunt (or invoke it by name, e.g. `/deep-seek` in Claude Code).

## Choosing a mode

If you don't name a mode, Deep Seek runs a **Full Audit** at **Deep** depth.

| You say | Mode |
|---|---|
| "Audit this repository." | Full Audit |
| "Do a security audit of the API." | Security Audit |
| "Hunt for bugs in the checkout code." | Bug Hunt |
| "Trace how password reset works end to end and look for problems." | Deep Investigation |
| "Review my staged changes." / "Review PR #42." / "Review `src/auth/`." | Change Review |

## Narrowing scope

Combine mode, depth, categories, and paths freely:

```text
Use deep-seek: quick security audit of services/payments only.
```

```text
Deep Seek, standard depth, categories: data integrity and API integrations. Exclude legacy/.
```

```text
Deep investigation of the file upload flow, from the React form to Cloud Storage rules.
```

```text
Review the diff between main and this branch with deep-seek. Focus on authorization.
```

## Depth

| Depth | Use when |
|---|---|
| Quick | You want a fast risk scan. Highest-risk surfaces only; the report says which categories were sampled. |
| Standard | Regular review. Every in-scope category, key workflows traced. |
| Deep (default) | Pre-launch, post-incident, due diligence. Everything in scope, every entry point, completeness over speed. |

## What happens during an audit

1. The agent confirms scope and starts read-only.
2. It maps the project (`scripts/detect-stack`) and reads code.
3. It runs safe checks (`scripts/detect-secrets`, `scripts/dependency-audit`, existing linters/type checks/tests when safe).
4. It audits each category with the matching checklist, then traces workflows across files.
5. It verifies every candidate finding and drops what it cannot support.
6. It shows the report in chat and offers next steps. **No files are changed.**

The agent may ask before running anything that could write files or reach external systems (installing packages, migrations, tests that hit real services).

## After the report

```text
Fix DS-SEC-001 and DS-DATA-001.
```

```text
Apply all Critical and High fixes, then re-verify.
```

```text
Make a prioritized remediation plan.
```

```text
Show suggested patches as diffs, but don't change any files.
```

```text
Export the report as HTML and JSON to ~/audits/myapp/.
```

```text
Here is last month's report (audits/2026-11.json). Re-audit and compare.
```

Fixes happen only when you ask. The agent confirms which findings are in scope, makes minimal changes, runs tests, reviews its diff, and re-verifies each finding (Phases 8–9).

## Running the scripts yourself

All scripts are read-only unless you pass `-o` to `audit-summary`. Paths below are relative to the skill directory.

```bash
python3 scripts/detect-stack /path/to/project
python3 scripts/detect-stack /path/to/project --json > stack.json
```

```bash
python3 scripts/detect-secrets /path/to/project
python3 scripts/detect-secrets /path/to/project --json --include-placeholders
```

```bash
python3 scripts/dependency-audit /path/to/project --dry-run
python3 scripts/dependency-audit /path/to/project --production-only
python3 scripts/dependency-audit /path/to/project --offline
```

```bash
python3 scripts/audit-summary report.json
python3 scripts/audit-summary report.json --format html -o report.html
python3 scripts/audit-summary report.json --compare previous.json
```

See the [README script reference](../README.md#scripts) for options and exit codes.

## Tips

- **Name the target precisely** in monorepos ("the `apps/admin` Next.js app").
- **Tell it what matters**: "we store medical data", "this handles payments", "this is an internal tool behind VPN". Context changes severity.
- **Give it the tools** you already use: if `semgrep`, `bandit`, or `gosec` is installed and configured, mention it; Deep Seek uses existing tools but never installs new ones.
- **Ask for a continuation** on very large repositories: "continue the deep audit with the remaining categories".
