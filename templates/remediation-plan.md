# Remediation Plan — <project name>

Source report: <report title/date/commit>
Prepared: <YYYY-MM-DD>

This plan orders verified findings by risk reduction per unit of effort. It changes no code. Each item lists the finding IDs it resolves so progress can be tracked against the original report.

## Priority 0 — Fix immediately

Critical findings, exposed secrets (rotate first, then remove), and anything actively exploitable.

| # | Finding(s) | Action | Effort | Owner | Verification after fix |
|---|---|---|---|---|---|
| 1 | DS-… | <specific change> | S / M / L | | <test or check that proves it is fixed> |

## Priority 1 — Fix this cycle

High findings and root causes that unlock several fixes at once.

| # | Finding(s) | Action | Effort | Owner | Verification after fix |
|---|---|---|---|---|---|

## Priority 2 — Planned work

Medium findings, missing tests on critical paths, hardening.

| # | Finding(s) | Action | Effort | Owner | Verification after fix |
|---|---|---|---|---|---|

## Priority 3 — Backlog

Low and Informational items.

| # | Finding(s) | Action | Effort | Owner | Verification after fix |
|---|---|---|---|---|---|

## Root-cause work

| Root cause | Findings | Structural change | Prevents recurrence by |
|---|---|---|---|

## Investigate before deciding

Unverified concerns that need a specific check before they become (or are dismissed as) findings.

| Concern | Check needed | Who can do it |
|---|---|---|

## Risk acceptance

Findings the team chooses not to fix. Record the reason and a review date; Deep Seek marks these `Accepted`.

| Finding | Reason | Accepted by | Review date |
|---|---|---|---|

## Fix workflow (when a coding agent applies fixes)

1. User names the finding IDs in scope.
2. Agent re-inspects current code for each finding.
3. Smallest reasonable change; project conventions preserved; no unrelated refactoring.
4. Relevant tests, type checks, and linters run; results reported verbatim.
5. Agent reviews its own diff.
6. Each finding re-verified and marked `Fixed` or `Unresolved`, with original evidence preserved.
