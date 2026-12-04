# NoSQL Stack Guide

Covers MongoDB (incl. Mongoose) and Redis. For Firestore see [firebase.md](firebase.md).

## MongoDB

- **Operator injection**: `User.findOne({ email: req.body.email, password: req.body.password })` — if the body is JSON or `qs`-parsed, an attacker sends `{"$ne": null}`. Cast inputs to strings, validate with a schema, or use `mongo-sanitize`/Mongoose `sanitizeFilter`.
- **`$where` / `$function` / `mapReduce`** with user input → server-side JavaScript execution.
- **Mass assignment**: `Model.findByIdAndUpdate(id, req.body)` — users can set any field, including operators like `$set` on privileged fields.
- **Authorization**: queries by `_id` without an owner filter (IDOR).
- **Schema**: Mongoose `strict` mode disabled; no validation on fields that drive logic; missing unique indexes (Mongoose `unique: true` creates an index, not a validator — and only if `autoIndex` runs).
- **Atomicity**: single-document operations are atomic; multi-document invariants need transactions (replica set required) or design changes. Use `$inc`, `findOneAndUpdate` with conditions for counters/balances.
- **Connection**: credentials in committed connection strings; `tls=false`; Atlas network access is a deployment concern (record as limitation).
- **Performance**: missing indexes for query shapes; unbounded `find()`; `$lookup` in hot paths; `skip` pagination at depth.

## Redis

- **Exposure**: no `requirepass`/ACL in configs; bound to `0.0.0.0` in docker-compose without network isolation.
- **Keys**: `KEYS *` in application code (blocks the server) — use `SCAN`. Missing TTLs on cache/session keys → memory growth; eviction policy (`maxmemory-policy`) appropriate for data that must not be lost.
- **Correctness**: Redis used as primary store without persistence config; distributed locks with `SET NX` but no expiry, or released without checking ownership token.
- **Injection**: building Lua scripts or commands from user input; key names from user input enabling cross-user access (`session:${req.query.id}`).
- **Serialization**: storing pickled/serialized objects and deserializing them (Python `pickle`, PHP `unserialize`) — anyone who can write Redis can execute code.
- **Rate limiting**: fixed-window counters with race between `INCR` and `EXPIRE` (use `SET` with `EX` + `INCR` in a transaction/Lua, or a library).

## False positives

- Mongo queries with inputs already validated as strings by a schema layer before the query.
- `KEYS` in one-off admin scripts, not request paths.
