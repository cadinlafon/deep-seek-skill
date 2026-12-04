# Deep Seek Audit Report — <project name>

| | |
|---|---|
| **Target** | <repository / directory / files / diff> |
| **Mode** | Full Audit / Security Audit / Bug Hunt / Deep Investigation / Change Review |
| **Depth** | Quick / Standard / Deep |
| **Commit** | <git commit or "working tree, uncommitted changes present"> |
| **Date** | <YYYY-MM-DD> |
| **Auditor** | <agent and model> |

**Scope:** <what was in scope, exclusions, and any user-specified focus>

> Deep Seek reports what was reviewed and what was found. It does not certify that the software is secure or free of defects.

## Executive summary

<3–6 sentences: overall posture, the most important problems, the highest-leverage fix. Plain language for a non-specialist reader.>

## Statistics

- **Findings:** <n> (<n> open)
- **Unverified concerns:** <n>
- **Categories completed:** <n> of <n> in scope
- **Files reviewed:** <n> · **excluded:** <n>
- **Tools executed:** <n> · **test runs:** <n>

### Findings by severity

| Severity | Count |
|---|---|
| Critical | |
| High | |
| Medium | |
| Low | |
| Informational | |

### Findings by category

| Category | Count |
|---|---|
| <Category> (`CODE`) | |

### Finding index

Sorted by severity, then confidence.

| ID | Severity | Confidence | Status | Title | Location |
|---|---|---|---|---|---|
| DS-XXX-001 | | | | | `path:line` |

## Root causes

- **<Root cause>** — <description> (findings: DS-…, DS-…)

## Findings

<One block per finding using templates/finding-template.md, in the same order as the index.>

## Unverified concerns

- **<Title>** (<Category>) — `path:line`
  <What looks wrong and why it could not be confirmed.>
  *Would confirm:* <the specific check, test, or information that would settle it>

## Coverage

### Categories

- **Completed:** <list>
- **Skipped:** <category: reason>

### Tools executed

| Tool | Command | Result |
|---|---|---|
| | | |

### Tests executed

| Command | Result |
|---|---|
| | |

<If none: "No tests were executed." and why.>

### Checks skipped

- **<check>:** <reason — tool missing, unsafe to run, out of scope>

### Files reviewed

<list, or count with collapsible list for large audits>

### Files excluded

- `<path>` — <reason>

## Limitations

- <What could not be assessed from the repository: console-only settings, runtime behavior, third-party systems.>
- <Coverage limits: sampled categories, unreviewed directories, time/context limits.>

## Next steps

I can:

1. Apply selected fixes (name the finding IDs).
2. Apply all approved fixes.
3. Produce a prioritized remediation plan.
4. Show suggested patches as diffs without changing files.
5. Export this report as Markdown, HTML, or JSON.

No files have been changed.
