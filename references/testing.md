# Testing and Test Coverage Checklist

Category code: `TEST`. Missing tests are a finding only when tied to a specific risk (critical path, past bug, security control) — not "coverage is below X%".

## What to investigate

1. **Test inventory** — frameworks, locations, how tests run (`package.json` scripts, `pytest.ini`, `go test`, CI workflow).
2. **Critical-path coverage** — auth, authorization, payments, data writes, webhooks, migrations, security rules/RLS. Are they tested at all?
3. **Test quality** — assertions that actually check behavior; tests that can fail; no tests that pass because they assert on mocks only.
4. **Negative tests** — unauthorized access, invalid input, error paths, boundary values.
5. **Flakiness sources** — real time, randomness, network, ordering dependencies, shared state between tests.
6. **Test isolation and safety** — tests that hit real external services or production databases; destructive tests without isolation.
7. **CI integration** — tests actually run in CI; failures block merge; skipped/`only`/`xit`/`@skip` left in.
8. **Security rule tests** — Firestore/Storage rules unit tests, Supabase RLS tests (pgTAP or integration).

## Why it matters

Tests are the evidence that the code does what the team believes it does. Gaps on critical paths mean regressions ship silently; tests that cannot fail give false confidence.

## Common failure patterns

- `it.only` / `fit` / `test.only` committed → most of the suite silently not running.
- `expect(mockFn).toHaveBeenCalled()` as the only assertion for complex logic.
- Snapshot tests updated blindly; huge snapshots no one reviews.
- Auth middleware mocked to always allow in every test → authorization never tested.
- Tests use `Date.now()` and fail at midnight or month-end.
- Test suite requires production credentials.
- CI runs `npm test || true`.

## Evidence to look for

- Test file locations and what they import (do they import the real module?).
- CI workflow test steps and their failure handling.
- Grep for `.only(`, `skip`, `xit`, `xdescribe`, `@pytest.mark.skip`, `t.Skip`, `#[ignore]`.

## How to validate

- Run the existing suite **only if** it is safe: read the test config first; confirm it does not hit external systems or real databases; ask the user if unsure. Report real pass/fail counts and the command used.
- If you did not run tests, say so and why.
- For "test cannot fail": reason about the assertion; optionally describe a mutation that would still pass.

## Questions to ask

- If I broke the authorization check here, which test would fail?
- Do these tests run in CI, and does a failure block deployment?
- What do these tests need to run, and is any of it production?

## Common false positives

- Low unit-test coverage in code well covered by integration/e2e tests — check all test types.
- Skipped tests with a linked issue and clear reason (Informational at most).

## Stack-specific considerations

- **JavaScript/TypeScript**: Jest, Vitest, Mocha, Playwright, Cypress; `--passWithNoTests` hiding empty suites.
- **Python**: pytest fixtures with `scope="session"` sharing state; Django `TestCase` vs `TransactionTestCase`.
- **Go**: `go test ./...`; race detector (`-race`) usage in CI.
- **Rust**: `cargo test`; `#[ignore]`.
- **Java**: JUnit 5, Spring `@SpringBootTest` with real profiles.
- **PHP**: PHPUnit, Pest; `RefreshDatabase` trait.
- **Firebase**: `@firebase/rules-unit-testing` with emulators.
- **Supabase**: `supabase test db` (pgTAP).
