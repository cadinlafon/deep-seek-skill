# API and External Integrations Checklist

Category code: `API`.

## What to investigate

1. **Inbound API surface** — every route/handler/resolver: method, path, auth, input validation, response shape, status codes.
2. **Contracts** — OpenAPI/GraphQL schema/tRPC/protobuf vs implementation vs client usage.
3. **Webhooks (inbound)** — signature verification using the raw body, timestamp tolerance (replay), idempotency on event ID, handling of unknown event types, response time (providers retry on timeout).
4. **Outbound calls** — timeouts, retries with backoff, circuit breaking, error handling, handling of non-2xx and malformed responses, pagination of provider APIs.
5. **Credentials for third parties** — scope (least privilege), storage, rotation, which environment uses which key (test vs live).
6. **Rate limits and quotas** — both ours (protecting endpoints) and theirs (respecting provider limits, handling 429).
7. **Data mapping** — currency/unit conversions, field renames, enum mappings that silently drop unknown values.
8. **Versioning** — pinned provider API versions, deprecated endpoints, SDK major versions.

## Why it matters

Integrations are where two systems' assumptions meet. Webhooks are public, unauthenticated-by-default endpoints that often trigger money movement or account changes. Outbound calls without timeouts are the most common source of cascading outages.

## Common failure patterns

- Stripe/GitHub/Slack webhook parsed with a JSON body parser before signature verification, so verification uses re-serialized JSON and either always fails or was disabled "temporarily".
- Webhook handler not idempotent: redelivery creates duplicate orders or credits.
- `fetch(url)` / `requests.get(url)` / `http.Get(url)` without a timeout.
- Retry on POST that is not idempotent and has no idempotency key.
- Frontend expects `data.items`; backend returns `data.results` on one code path.
- Error responses return 200 with `{ "error": ... }`, and the client treats them as success.
- Pagination: only the first page of provider results is processed.
- Live API key used in development/test configs, or test key in production config.

## Evidence to look for

- Handler code with its middleware chain and body parser configuration.
- Client call sites alongside the server handler they hit — compare field by field.
- HTTP client construction (timeouts, agents, retry config).
- Provider SDK version and the API version header/config.

## How to validate

- For each contract mismatch, show both sides with line references and the input that exercises the mismatched path.
- For webhooks, confirm verification is on the raw bytes, with the correct secret, before any side effect, and that failures return non-2xx.
- Check whether a global HTTP client sets timeouts before reporting a missing one at a call site.

## Questions to ask

- What happens if the provider sends this event twice? Late? Out of order? With a type we don't handle?
- What happens if the provider takes 60 seconds to respond? Returns HTML? Returns 500?
- Does every client of this endpoint agree on its response shape?
- Is this key scoped to exactly what the integration needs?

## Common false positives

- Missing timeout where the SDK has a documented default timeout (verify the default for that SDK version).
- Webhook "missing signature verification" when verification happens in a gateway or framework integration (e.g. a provider's official middleware) — confirm it is wired up.
- Publishable/public keys flagged as secrets.

## Stack-specific considerations

- **REST / GraphQL**: see [stacks/api-styles.md](stacks/api-styles.md).
- **Express**: `express.raw({ type: 'application/json' })` must apply to the webhook route *before* `express.json()`.
- **Next.js route handlers**: read raw body with `await req.text()` for signature verification.
- **FastAPI / Flask / Django**: use `await request.body()` / `request.get_data()` / `request.body` for raw bytes.
- **Serverless / edge**: execution time limits vs provider retry windows; background work after response may be killed unless using `waitUntil` or a queue.
- **Cloudflare Workers**: `ctx.waitUntil` for post-response work; subrequest limits. See [stacks/cloud-edge.md](stacks/cloud-edge.md).
