# API Styles Guide: REST and GraphQL

## REST

- **Inventory first**: list every method + path + auth requirement. Compare to frontend calls and API docs (OpenAPI specs if present).
- **Authorization per verb**: `GET` often checked, `PUT`/`PATCH`/`DELETE` on the same resource forgotten (or vice versa).
- **Object-level authorization (BOLA/IDOR)** for every `:id` parameter; **function-level** for admin routes.
- **Mass assignment**: request bodies bound to models; `PATCH` accepting server-controlled fields.
- **Excessive data exposure**: returning full ORM objects (password hashes, tokens, internal flags, other users' emails); relying on the frontend to hide fields.
- **Status codes and errors**: consistent error shape; 4xx vs 5xx correctness; no stack traces; don't return 200 for failures.
- **Pagination/limits**: `limit` parameter capped server-side.
- **Method semantics**: `GET` endpoints with side effects (CSRF-able, prefetched by browsers/crawlers).
- **Versioning**: old versions still routed without the newer security fixes.
- **CORS**: per-route vs global; reflected origins with credentials.
- **Rate limiting**: auth endpoints, OTP, password reset, enumeration-prone endpoints (`/users/exists?email=`).

## GraphQL

- **Authorization in resolvers**: GraphQL has one endpoint, so route-level middleware only authenticates. Every resolver (including nested fields like `user { orders { ... } }`) must authorize. Check directive-based auth (`@auth`, `@hasRole`) coverage and default behavior for fields without directives.
- **Introspection** enabled in production (Informational/Low — schema disclosure, not a vulnerability by itself).
- **Query cost**: depth limits, complexity/cost analysis, pagination caps, alias and batch limits (aliases can multiply expensive fields or brute-force login mutations in one request).
- **N+1**: resolvers without DataLoader/batching.
- **Errors**: `formatError`/masking — internal errors and stack traces leaked in `errors[].extensions`.
- **CSRF**: GraphQL over `GET` or `application/x-www-form-urlencoded`/`multipart` with cookie auth (Apollo Server 4 has CSRF prevention on by default — check it is not disabled).
- **Input validation**: custom scalars, enum handling, nullable vs non-null mismatches between schema and resolver return values.
- **Subscriptions**: authentication on WebSocket connection init; authorization per subscription filter.
- **Persisted queries**: if allowlisting is claimed, confirm arbitrary queries are actually rejected.

## Contract drift (both styles)

- Generated clients/types out of date vs schema (`openapi-typescript`, GraphQL Codegen) — check generation is in CI or the build.
- Fields renamed on the server, still read by the client (shows as `undefined`, not an error).
