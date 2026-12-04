# Code Consistency and Duplication Checklist

Category code: `CON`. Report inconsistencies that cause or risk defects. Pure style differences already covered by a formatter or linter are not findings.

## What to investigate

1. **Divergent duplicates** — the same rule/calculation/validation implemented in several places with different behavior.
2. **Inconsistent contracts** — the same concept with different names/types/units across modules (`userId` string vs number, `amount` in cents vs dollars, `createdAt` ISO string vs timestamp).
3. **Inconsistent error handling** — some paths throw, some return `null`, some return `{ error }`; callers assume one convention.
4. **Inconsistent security application** — most routes use the auth helper; a few hand-roll checks or skip them.
5. **Copy-paste errors** — duplicated blocks where one variable wasn't renamed (`user.firstName` used in a `lastName` field).
6. **Multiple libraries for one job** — two date libraries, two HTTP clients, two validation libraries with different semantics.
7. **Stale shared code** — a shared component/helper changed for one consumer, breaking assumptions of another.
8. **Naming that misleads** — `isValid` that doesn't validate everything, `sanitize` that only trims.

## Why it matters

Inconsistency is where bugs hide during maintenance: a fix applied to one copy but not the other, or a caller relying on a convention that a callee doesn't follow.

## Common failure patterns

- `formatCurrency` in `utils/` and another in `components/` with different rounding.
- Frontend validates password length ≥ 8; backend ≥ 6; reset flow ≥ 12.
- Copy-pasted handler for `PUT /posts/:id` from `PUT /comments/:id` still checks `comment.ownerId`.
- One API module returns `undefined` on not-found, another throws `NotFoundError`; the caller checks only for `undefined`.

## Evidence to look for

- Side-by-side snippets of each copy with line references, and the concrete input where they disagree.
- Grep results for the concept's names across the codebase.

## How to validate

- Demonstrate divergence with an input, or show that a caller's assumption is violated by a callee.
- Confirm both copies are live (not one dead).

## Questions to ask

- If someone fixes this bug here, where else must they fix it?
- Does every caller agree with this function's error convention?
- Are these two implementations supposed to be the same?

## Common false positives

- Intentional per-context differences (admin vs user validation) — check for comments, tests, or naming that indicates intent.
- Generated code duplicates.
- Formatting/style differences.

## Stack-specific considerations

- **TypeScript**: types that claim consistency the runtime doesn't enforce (`as` casts, `any`, unvalidated JSON).
- **Python**: mixed sync/async variants of the same function drifting.
- **Monorepos**: same utility published from multiple packages at different versions.
- **Frontend/backend in different languages**: shared enums/constants duplicated by hand rather than generated.
