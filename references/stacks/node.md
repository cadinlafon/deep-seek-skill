# Node.js Stack Guide

Covers Node.js, Express, Fastify, NestJS, and serverless Node handlers.

## Security

- **Middleware order (Express)**: `app.use(auth)` only protects routers registered *after* it. Routers mounted before auth, or `app.use('/admin', adminRouter)` without auth on that router, are unprotected.
- **Fastify**: auth usually in `onRequest`/`preHandler` hooks; hooks are encapsulated per plugin — a hook registered inside one plugin does not apply to sibling plugins unless wrapped with `fastify-plugin`.
- **NestJS**: guards via `@UseGuards` or global `APP_GUARD`; check `@Public()`-style decorators and which controllers lack guards. `ValidationPipe` needs `whitelist: true` / `forbidNonWhitelisted` to strip unknown fields (mass assignment).
- **Validation**: zod/joi/yup/ajv/class-validator — confirm the parsed result is used, not the original `req.body`.
- **Injection**: `child_process.exec` with interpolated strings (prefer `execFile` with args array); `vm` is not a security boundary; dynamic `require(userInput)`.
- **Prototype pollution**: deep-merge of user objects (`lodash.merge` old versions, custom merge), `obj[key] = value` with user-controlled `key` (`__proto__`, `constructor`).
- **Path traversal**: `path.join(base, req.params.file)` without normalizing and checking the result starts with `base`; `res.sendFile` without `root` option.
- **SSRF**: `fetch`/`axios`/`got` with user URLs.
- **Headers/cookies**: `helmet` presence; `cookie` options `httpOnly`, `secure`, `sameSite`; `express-session` with `MemoryStore` in production (leaks memory, not shared across instances); default `secret`.
- **Trust proxy**: `app.set('trust proxy', true)` lets clients spoof `X-Forwarded-For` → rate-limit bypass, wrong IP logging.
- **JWT**: `jsonwebtoken.decode` vs `verify`; `algorithms` option not pinned; secrets from env with fallbacks.

## Bugs and logic

- Missing `return` after `res.send/json/redirect` → double response.
- Express 4 does not forward rejected promises to the error handler (Express 5 does) — async handlers without try/catch or a wrapper crash or hang.
- `forEach(async ...)`; `Promise.all` with no concurrency cap; unhandled rejections (crash the process by default in Node ≥ 15).
- `req.query` values may be arrays or objects (`?a=1&a=2`, `?a[b]=1` with `qs`) — type confusion, NoSQL operator injection.
- Number parsing: `parseInt(x)` returning `NaN` passed to queries.

## Performance and reliability

- Synchronous APIs in handlers (`readFileSync`, `crypto.pbkdf2Sync`, `bcrypt.hashSync`).
- Body size limits (`express.json({ limit })`; default 100kb in Express) — check custom raised limits.
- DB clients instantiated per request; no graceful shutdown (`server.close`, pool end on `SIGTERM`).
- Large in-memory caches/maps without eviction.

## Dependencies

- `npm audit --omit=dev` for production-relevant advisories. Workspaces: audit from the root.
- `postinstall` scripts in the project; `overrides` hiding vulnerable transitive versions (verify in lockfile).

## False positives

- `exec` with constant strings.
- `eval` inside bundled dependencies' build tooling.
- Express apps behind a gateway that performs auth — verify the gateway config exists in-repo or record as a limitation.
