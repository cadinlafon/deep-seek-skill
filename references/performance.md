# Performance and Resource Management Checklist

Category code: `PERF`. Report performance issues only with a plausible load scenario and a concrete code path. Micro-optimizations are not findings.

## What to investigate

1. **Database access patterns** — N+1 queries, unbounded queries (no `LIMIT`), missing indexes for frequent filters/sorts, full collection scans, `SELECT *` on wide tables in hot paths.
2. **Unbounded growth** — in-memory caches without eviction, arrays accumulating per request, listeners/intervals never cleared, log files without rotation.
3. **Blocking work** — synchronous CPU or I/O on the event loop / request thread (sync file reads, `bcrypt` sync, large JSON parse, regex backtracking).
4. **Payload sizes** — large API responses, missing pagination, images not resized, client bundles including server-only or huge libraries.
5. **Resource lifecycle** — DB connections, file handles, HTTP clients, goroutines, threads, subscriptions not closed; pool sizes vs serverless concurrency.
6. **Frontend rendering** — re-render storms, large lists without virtualization, expensive work in render, waterfalls of sequential fetches.
7. **Cost amplification** — endpoints where one request triggers many paid API calls, emails, or function invocations; Firestore reads per page view.
8. **Algorithmic complexity** — nested loops over user-sized collections, repeated linear searches that should be maps.
9. **ReDoS** — regexes with nested quantifiers applied to user input.

## Why it matters

Performance defects become availability defects under load, and cost defects on usage-billed platforms (Firestore reads, serverless invocations, LLM tokens).

## Common failure patterns

- Loop over orders, query customer per order.
- `findAll()` with no limit on an endpoint whose data grows forever.
- New `PrismaClient()` / DB pool created per request or per serverless invocation without reuse.
- `setInterval` in a React component without cleanup.
- Firestore `onSnapshot` on a whole collection in a list view.
- `fs.readFileSync` in a request handler.
- `/(a+)+$/`-style regex on request input.

## Evidence to look for

- The loop and the query inside it; the expected cardinality.
- The absence of `LIMIT`/pagination and evidence the dataset is user-growable.
- Index definitions (migrations, `firestore.indexes.json`) vs query filters/orderings.
- Where clients/pools are instantiated relative to the request lifecycle.

## How to validate

- Estimate the cost: queries per request as a function of data size. State the assumption.
- Check for batching layers (DataLoader, ORM `include`/`select_related`/`prefetch_related`, `IN` queries) that already solve it.
- Run existing benchmarks or profilers only if present and safe; do not add load against shared environments.

## Questions to ask

- What is N in production, and how fast does it grow?
- What does one page view cost in queries, reads, or API calls?
- What is released when this request/component/job ends?

## Common false positives

- N+1 over a collection guaranteed to be tiny (e.g. fixed list of 3 plans).
- Sync I/O at startup/config load (not per request).
- Missing index on a table that is small by design (still Informational if growth is plausible).
- ORM lazy loading that is actually eager due to configuration elsewhere.

## Stack-specific considerations

- **React/Next.js**: client components importing server-heavy libraries; missing `key`; unmemoized context values triggering tree-wide re-renders; sequential `await` in server components that could run in parallel.
- **Django**: `select_related` / `prefetch_related` absence in list views and serializers.
- **Rails-like ORMs (Eloquent, ActiveRecord-style)**: `with()` eager loading.
- **GraphQL**: resolvers without DataLoader; no query cost limit.
- **Go**: goroutine leaks on blocked channels; missing `resp.Body.Close()`.
- **Node**: unbounded `Promise.all` over thousands of items (no concurrency limit).
- **Firestore**: per-document reads in loops; listeners not detached; missing composite indexes cause runtime errors, not just slowness.
- **Redis**: `KEYS *` in production code; missing TTLs on cache keys.
