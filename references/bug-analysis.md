# Bugs and Application Logic Checklist

Category code: `BUG`. Load while auditing functional and logical correctness.

## What to investigate

1. **Business rules** — prices, totals, discounts, quotas, limits, eligibility, state transitions. Compare the code to documented or obvious intent.
2. **Control flow** — early returns, missing `return` after sending a response, fall-through `switch` cases, inverted conditions, unreachable branches.
3. **Asynchrony** — missing `await`, unhandled promise rejections, `forEach` with async callbacks, race conditions between concurrent requests, stale closures in UI code.
4. **State** — shared mutable state across requests, module-level caches keyed incorrectly, UI state that is not reset between screens or users.
5. **Boundaries** — off-by-one, empty collections, `null`/`undefined`/`None`, zero, negative numbers, very large values, Unicode, time zones, DST, leap years, locale formatting.
6. **Numeric correctness** — floating-point money, integer overflow, rounding direction, division by zero, unit mismatches (cents vs dollars, ms vs s).
7. **Type coercion** — `==` in JS, truthiness of `0`/`""`, string vs number IDs, `parseInt` without radix, JSON number precision for 64-bit IDs.
8. **Error paths** — errors swallowed, wrong status codes, partial writes left behind on failure, retries that duplicate side effects.
9. **Idempotency** — double-submit, double-click, webhook redelivery, retried jobs.
10. **Date and time** — server vs client time zone, storing local time without zone, comparing date strings, `new Date("YYYY-MM-DD")` parsed as UTC.

## Why it matters

Logic bugs pass type checks and linters. They show up as wrong charges, lost data, double-sent emails, or users seeing each other's state — often silently.

## Common failure patterns

- `res.send()` inside a branch without `return`, then a second `res.send()` → "headers already sent".
- `items.forEach(async (i) => await save(i))` — the caller continues before saves finish; errors vanish.
- `if (user.balance > amount)` instead of `>=`; or the check and the debit are not atomic.
- `total = price * qty * (1 - discount)` on floats, then stored as a float.
- `useEffect` missing a dependency, so the UI shows stale data after navigation.
- Pagination using `offset` on a table that changes between pages → duplicates/skips.
- `Array.prototype.sort()` without a comparator on numbers.
- `catch (e) {}` or `except: pass` hiding real failures.
- Status set to `"complete"` before the operation that it describes succeeds.
- Retry loop around a non-idempotent call (charge, send email, insert).

## Evidence to look for

- The exact branch/expression, plus the input that reaches it and the output it produces.
- For races: the read and the write, and the absence of a transaction, lock, or conditional update between them.
- For async bugs: the call site, the missing `await`, and what the caller does next.
- Tests (or their absence) that cover the edge case.

## How to validate

- Walk the code with a concrete input (write the values down). Show expected vs actual result.
- Where a test runner exists, write a minimal reproduction **only in a temporary location or as a suggestion** unless the user authorized edits. Report whether you actually ran it.
- Check callers: a function that misbehaves on `null` is only a bug if something can pass `null`.
- Check whether the framework already handles it (e.g. Express 5 catches async errors; React strict mode double-invokes effects in development only).

## Questions to ask

- What happens if this runs twice? Concurrently? Out of order?
- What if the list is empty, the string is empty, the number is 0 or negative?
- What if the external call succeeds but the next step fails?
- Is this the same rule implemented elsewhere, and do they agree?
- What time zone is this date in, and who decided?

## Common false positives

- "Missing `await`" on a deliberately fire-and-forget call that has its own `.catch` (still check it is intentional).
- `==` comparisons where both operands are guaranteed to be the same type.
- Floating-point arithmetic in display-only code where precision does not matter.
- Empty `catch` blocks with a comment explaining why the error is expected and harmless (verify the claim).
- Apparent off-by-one that matches an inclusive/exclusive API contract.

## Stack-specific considerations

- **React**: effect dependencies, keys in lists (index keys + reordering), state updates on unmounted components, controlled vs uncontrolled inputs.
- **Vue**: reactivity loss when destructuring `reactive()` objects; mutating props.
- **Angular**: subscriptions never unsubscribed; change detection with `OnPush` and mutated objects.
- **Node**: event-loop blocking work, unhandled rejections crashing the process (Node ≥ 15 default).
- **Python**: mutable default arguments, late-binding closures in loops, naive vs aware `datetime`, integer division changes.
- **Go**: loop variable capture in goroutines (pre-Go 1.22), nil map writes, ignored `err`, `defer` in loops.
- **Rust**: `unwrap()`/`expect()` on user-controlled data → panics; integer overflow wraps in release builds.
- **Java**: `==` on `String`/boxed types, `Optional.get()` without check, `BigDecimal` equality vs `compareTo`.
- **SQL**: `NULL` semantics in `WHERE x != 'a'`, `COUNT(col)` vs `COUNT(*)`, implicit casts.
