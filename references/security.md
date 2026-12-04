# Security Checklist

Category code: `SEC`. Load this file only while auditing security. Load the stack guides in [stacks/](stacks/README.md) for technologies actually present.

## What to investigate

1. **Authentication** — how identity is established, sessions issued, tokens validated, passwords stored, accounts recovered.
2. **Authorization** — who may do what to which object. Ownership checks, role checks, tenant isolation, admin-only paths.
3. **Injection** — SQL/NoSQL, OS command, template, LDAP, XPath, header, log, and code injection (`eval`, dynamic `require`/`import`, deserialization).
4. **Cross-site scripting** — any path from user data to HTML, attributes, URLs, inline scripts, or `innerHTML`-style sinks.
5. **Request forgery** — CSRF on cookie-authenticated state-changing routes; SSRF where the server fetches user-supplied URLs.
6. **File handling** — uploads (type, size, storage location, served content type), path traversal in reads/writes/zip extraction.
7. **Secrets** — hardcoded credentials, secrets shipped to the client bundle, secrets in logs, error pages, or CI output.
8. **Cryptography** — algorithm choice, randomness source for tokens, key management, signature verification, timing-safe comparison.
9. **Transport and browser protections** — TLS enforcement, cookie flags, CORS, CSP, framing, open redirects.
10. **Abuse resistance** — rate limiting on login, sign-up, password reset, OTP, expensive endpoints, and outbound messaging.
11. **Sensitive data exposure** — over-broad API responses, PII in logs or analytics, verbose errors, debug endpoints.

## Why it matters

Security defects are usually reachable by anyone who can send a request. A single missing authorization check on one route is often enough to expose every user's data. Most real breaches come from broken access control and leaked secrets, not exotic exploits.

## Common failure patterns

- Route protected in the frontend router but not on the server.
- `GET /api/orders/:id` checks that the user is logged in but not that the order belongs to them (IDOR / BOLA).
- Role read from a client-controlled field (`req.body.role`, JWT claim not verified, custom header).
- Mass assignment: `User.update(req.body)` lets a user set `isAdmin`, `balance`, `ownerId`.
- JWT verified with `decode` instead of `verify`; `alg: none` accepted; secret is a weak default.
- String-built queries: `` `SELECT * FROM users WHERE email = '${email}'` ``.
- `dangerouslySetInnerHTML`, `v-html`, `[innerHTML]`, `{@html}`, `|safe`, `{!! !!}` with user data.
- Server fetches `req.query.url` without allowlisting (SSRF into cloud metadata `169.254.169.254`).
- Password reset tokens generated with `Math.random()` or that never expire or are reusable.
- Comparison of secrets/signatures with `==` instead of a constant-time function.
- Webhook handler that trusts the payload without verifying the provider signature.
- CORS reflecting any `Origin` with `credentials: true`.
- Service-role / admin keys used in client code (Firebase Admin, Supabase `service_role`, Stripe secret key).

## Evidence to look for

- The full route list (from Phase 2) annotated with the middleware/guards applied to each.
- The query or ORM call and the exact origin of every interpolated value.
- The sink (HTML, shell, SQL, filesystem, URL fetch) and the full path from a request field to it.
- Session/token configuration: cookie options, JWT library calls and options, expiry, rotation.
- Environment variable names that reach client bundles (`NEXT_PUBLIC_*`, `VITE_*`, `REACT_APP_*`, `PUBLIC_*`).

## How to validate

- **Trace the source**: confirm that attacker-controlled data actually reaches the sink, and through which transformations.
- **Check every mitigation layer**: framework auto-escaping, parameterization by the ORM, validation schemas, global middleware, reverse-proxy rules, database security rules.
- **Check reachability**: is the code mounted, exported, routed, deployed? Dead code is at most Informational.
- **Safe demonstration** (only local, only with permission when it executes code): a unit test or a request to a local dev server showing the bypass. Never run attacks against deployed or third-party systems.
- For authorization, write out the matrix: actor × resource × action, and confirm each cell against the code.

## Questions to ask

- Who can call this? What stops a different user from passing a different ID?
- If I control this field, where does it end up?
- What happens if this header/cookie/claim is missing, duplicated, or forged?
- Is the secret ever sent to a browser, a log, or an error response?
- What happens on the 10,000th request per minute?

## Common false positives

- Parameterized queries that look like concatenation (e.g. tagged templates in `postgres`, `sql\`...\``, Prisma `$queryRaw` tagged form, Knex bindings).
- `innerHTML` with constant or already-sanitized content (check the sanitizer is actually applied and configured safely).
- Public API keys that are designed to be public: Firebase web config `apiKey`, Supabase `anon` key, Stripe publishable key, Google Maps browser key (but check restrictions and the security rules/RLS behind them).
- Test fixtures, example configs, and documentation containing placeholder credentials.
- `eval`-like calls in build tooling that never touch request data.
- Missing CSRF tokens on APIs authenticated purely by `Authorization: Bearer` headers (not cookies).
- Admin routes that are protected by an upstream gateway — verify the gateway config before dismissing or reporting.

## Stack-specific considerations

- **React / Vue / Angular / Svelte**: auto-escaping protects text interpolation; raw-HTML escape hatches and `href`/`src` with `javascript:` URLs do not. See [stacks/frontend.md](stacks/frontend.md).
- **Next.js / Nuxt / SvelteKit**: server actions and route handlers are public endpoints — each needs its own auth check. Middleware matchers frequently miss paths.
- **Express / Fastify**: check middleware order; an auth middleware mounted after a router does not protect it. See [stacks/node.md](stacks/node.md).
- **Django / Flask / FastAPI**: `@csrf_exempt`, `mark_safe`, `|safe`, raw SQL via `extra()`/`raw()`/`text()`, FastAPI dependencies missing on a router. See [stacks/python.md](stacks/python.md).
- **Laravel / PHP**: `$guarded = []`, `{!! !!}`, `DB::raw`, `unserialize` on user input. See [stacks/php-laravel.md](stacks/php-laravel.md).
- **Spring**: `permitAll()` ordering in `SecurityFilterChain`, actuator exposure, SpEL injection. See [stacks/java-spring.md](stacks/java-spring.md).
- **Go / Rust**: `fmt.Sprintf` into SQL, `text/template` for HTML, `unsafe` blocks, `exec.Command("sh", "-c", ...)`. See [stacks/go.md](stacks/go.md), [stacks/rust.md](stacks/rust.md).
- **Firebase / Supabase**: the security rules or RLS policies *are* the authorization layer for client-side queries. See [stacks/firebase.md](stacks/firebase.md), [stacks/supabase.md](stacks/supabase.md).
- **GraphQL**: per-field and per-resolver authorization, introspection in production, query depth/cost limits. See [stacks/api-styles.md](stacks/api-styles.md).
