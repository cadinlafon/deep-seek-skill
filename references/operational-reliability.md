# Operational Reliability and Error Handling Checklist

Category code: `OPS`.

## What to investigate

1. **Error handling** — errors caught at the right level, logged with context, converted to safe user-facing messages; no swallowed errors; consistent global error handler.
2. **Failure modes of dependencies** — behavior when the database, cache, queue, or third-party API is slow, down, or returns garbage. Timeouts, retries with backoff and jitter, circuit breakers, fallbacks.
3. **Process lifecycle** — graceful shutdown (drain connections, finish in-flight work), unhandled exception/rejection handlers, health/readiness checks that reflect real dependencies.
4. **Background work** — jobs, queues, cron: retries, dead-letter handling, idempotency, visibility of failures, overlapping runs.
5. **Observability** — structured logs, correlation/request IDs, metrics or error reporting (Sentry etc.), alerting hooks; **no secrets/PII in logs**.
6. **Resource limits** — request body size limits, upload limits, memory/time limits for functions, connection pool limits.
7. **Data recovery paths** — what an operator does when a job fails halfway; reconciliation tooling for payments/webhooks.
8. **Startup safety** — config validation, migrations on boot racing across replicas.

## Why it matters

Reliability defects turn small upstream problems into outages and silent data loss. Error handling that leaks stack traces is also a security issue (cross-reference `SEC`).

## Common failure patterns

- `catch (e) { console.log(e) }` then continuing as if successful.
- Express error handler sends `err.stack` to clients in production.
- Health check returns 200 without checking the database.
- Cron job without a lock running concurrently on multiple instances.
- Queue consumer acknowledges the message before processing completes.
- Logging entire request bodies including passwords or tokens.
- No body size limit on JSON/upload endpoints.
- Serverless function does work after returning the response, which the platform may freeze or kill.

## Evidence to look for

- Global error handlers and their production behavior.
- Try/catch blocks around side effects and what happens after the catch.
- Logger calls with request/user objects.
- Job scheduler config and locking.

## How to validate

- Trace a failure: pick a dependency, make it fail at a specific call, and follow the code to the user-visible and data-visible outcome.
- Confirm whether a framework provides the behavior (e.g. a platform's built-in retries for background functions — which then requires idempotency).

## Questions to ask

- If this call fails, does the user know? Does an operator know? Is data left half-written?
- What happens on deploy while requests are in flight?
- Could an operator diagnose this failure from the logs without seeing secrets?

## Common false positives

- Errors intentionally swallowed for non-critical telemetry calls (should still be logged at debug level; Informational at most).
- Missing retries where the caller/platform retries (e.g. queue redelivery).

## Stack-specific considerations

- **Node**: `process.on('unhandledRejection')`; Express 4 does not catch async errors without a wrapper; Fastify has built-in async error handling.
- **Python**: ASGI lifespan events for startup/shutdown; Celery `acks_late` and idempotency.
- **Go**: `http.Server.Shutdown`; `context` propagation for cancellation; ignoring returned `err`.
- **Rust**: panics in async tasks are isolated per task but lost unless the `JoinHandle` is awaited.
- **Java/Spring**: `@ControllerAdvice`, `server.error.include-stacktrace`.
- **Firebase Functions / Cloud Functions**: background function retries must be explicitly enabled and handlers made idempotent.
- **Cloudflare Workers**: `ctx.waitUntil`, CPU time limits.
