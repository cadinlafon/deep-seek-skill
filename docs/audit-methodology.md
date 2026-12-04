# Audit Methodology

This document explains *why* Deep Seek works the way it does and gives technique for the hardest parts: mapping, workflow tracing, verification, and severity. The operational steps live in [SKILL.md](../SKILL.md).

## Principles

1. **Evidence before claims.** A finding is a claim about code. It needs the code.
2. **Leads are not findings.** Scanners, grep hits, and "this looks wrong" start investigations; they do not end them.
3. **Context decides severity.** The same line of code can be Critical in one app and Informational in another.
4. **Coverage is reported honestly.** What was not reviewed matters as much as what was found.
5. **Audit and fix are separate acts.** Read-only until the user explicitly asks for changes.

## The nine phases at a glance

| Phase | Output |
|---|---|
| 1. Scope and safety | Confirmed target, mode, depth, exclusions, permitted actions |
| 2. Project intelligence | Project map: stack, entry points, endpoint inventory, data flows, trust boundaries |
| 3. Deterministic analysis | Tool results (as leads), list of tools run and skipped |
| 4. Category auditing | Candidate findings per category |
| 5. Cross-file investigation | Candidate findings from traced workflows and contract comparisons |
| 6. Verification | Verified findings, unverified concerns, dropped candidates |
| 7. Reporting | Report shown in chat (files only on request) |
| 8. Remediation planning | Offers; fixes only on explicit request |
| 9. Final verification | Re-verified statuses after fixes, regressions checked |

## Building the project map (Phase 2)

A good map makes Phases 4–6 mechanical. Capture at least:

- **Endpoint inventory** — every route, server action, resolver, function, webhook, and scheduled job, with the auth mechanism applied to each. Build it from the framework's routing source of truth (route files, decorators, router registrations), not from the frontend.
- **Data stores** — each database/collection/bucket, who can access it (server only? client with rules?), and with which credential.
- **Trust boundaries** — draw a line wherever data crosses from less-trusted to more-trusted: browser → server, webhook provider → handler, user upload → storage → processing, CI on a fork → CI with secrets.
- **Critical workflows** — sign-up, login, password reset, payments, uploads, sharing/permissions, admin actions, data export/deletion.

## Workflow tracing technique (Phase 5)

Pick a workflow from the map and follow one concrete request through the code. Write the trace down as a chain of `file:line` hops:

```
ShareDialog.tsx:40  fetch('/api/share', {noteId, ownerId, email})
  → app/api/share/route.ts:11  POST handler (no session lookup)
  → route.ts:14  service-role client (bypasses RLS)
  → route.ts:15  .eq('owner_id', ownerId)  ← ownerId from body
  → route.ts:18  insert into note_shares (permission: 'write')
  → 20260301_notes.sql:22  notes SELECT policy honors note_shares
```

At each hop ask: *what does this step assume about its input, and who guaranteed it?* Defects appear where an assumption has no guarantor.

Contract comparison is a variant: put the producer and consumer side by side (API response vs frontend reader, migration vs ORM model, rule vs query) and compare field by field.

## Verification (Phase 6)

For each candidate, answer in order:

1. **Does the code exist as described?** Re-open the file, check lines, copy the snippet.
2. **Is it reachable?** Find a real entry point that leads here. Unreachable code is at most Informational.
3. **Can the triggering input actually arrive?** Types, validation, and framework parsing may prevent it.
4. **Is it already mitigated?** Middleware, framework defaults, ORM parameterization, rules/RLS, proxy config, a check in the caller.
5. **What is the realistic impact?** In this deployment, for these users and data.
6. **Is it a duplicate or symptom?** Merge, or link through a root cause.

If any answer is "unknown" and you cannot resolve it, the item is an **unverified concern**, with a note on what would settle it.

### Safe demonstrations

A demonstration is strong evidence but must be safe:

- Local only. Never against deployed, shared, or third-party systems.
- No writes outside temporary directories unless the user authorized them.
- Prefer existing test infrastructure (emulators, local DB, unit tests) — and ask before starting services.
- Report exactly what was run and the result. If you did not run it, do not imply that you did.

## Severity and confidence calibration

Severity answers *how bad if real*; confidence answers *how sure it is real*. Keep them independent.

| Example | Severity | Confidence |
|---|---|---|
| Service-role key in client bundle, traced to `NEXT_PUBLIC_` variable used in a client component | Critical | High |
| IDOR on order lookup, ownership check absent, route reachable | High | High |
| SQL built with string concatenation, but input comes from an internal enum after validation | Low or drop | High |
| Missing rate limit on login; hosting platform may provide protection not visible in repo | Medium | Medium |
| Vulnerable transitive dependency; vulnerable function not imported anywhere | Informational | High |
| Regex might be vulnerable to ReDoS; untested | — (unverified concern) | Low |

Adjust advisory CVSS for reachability and context, and say why.

## Change Review specifics

For a diff or PR:

- Review changed lines **and** what they touch: callers of changed functions, consumers of changed types, routes guarded by changed middleware.
- Check whether the change removes a protection (deleted check, loosened rule, widened CORS, new public route).
- New dependencies, workflow changes, and config changes deserve their own look even if small.
- Report pre-existing problems discovered in passing as a separate, clearly labeled section (they are not caused by the change).

## Depth and large repositories

At Deep depth on large repositories, completeness takes priority over speed:

- Work through the endpoint inventory systematically; mark each endpoint reviewed.
- Keep a running coverage list per category.
- If context or time runs out, stop cleanly and report exact coverage. Offer to continue with the remaining areas.
- Subagents or parallel workers (where the agent supports them) can take one category or one app each; the main agent verifies and deduplicates.

## Re-audits

When a previous report exists, every carried-forward finding is re-verified against current code. Statuses update to `Fixed`, `Unresolved`, `Accepted`, or remain `Confirmed`. `audit-summary --compare` helps match findings across reports, but matching is a hint, not verification.
