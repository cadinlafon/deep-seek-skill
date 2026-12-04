# Data Integrity and Database Security Checklist

Category code: `DATA`.

## What to investigate

1. **Schema and constraints** — primary keys, foreign keys, `NOT NULL`, `UNIQUE`, `CHECK`, enum types. Are invariants enforced by the database or only hoped for by the app?
2. **Transactions** — multi-step writes (create order + decrement stock + charge) wrapped atomically? Correct isolation level for read-modify-write?
3. **Concurrency** — lost updates, double-spend, duplicate rows from concurrent inserts; optimistic locking or conditional updates.
4. **Migrations** — destructive changes without backfill, migrations that lock large tables, divergence between migration files and the ORM models/types.
5. **Database access control** — Row Level Security, Firestore/Storage rules, database user privileges, which key/role each component connects with.
6. **Data validation at write time** — server-side validation for every write path, including admin tools, imports, webhooks, and background jobs.
7. **Deletion and retention** — cascades, orphaned rows/files, soft-delete leaks (deleted records still returned), GDPR-style erasure.
8. **Backups and recovery** — documented? tested? (Report as limitation if not determinable from the repo.)
9. **Data at rest and in transit** — sensitive fields encrypted where required; connection strings enforce TLS.
10. **Multi-tenancy** — every query scoped by tenant; no tenant ID taken from the client without verification.

## Why it matters

Corrupt or leaked data is usually permanent. Bugs in application code can be redeployed away; a week of double-charged orders or cross-tenant reads cannot.

## Common failure patterns

- `SELECT` balance → compute in app → `UPDATE` balance, without a transaction or `WHERE balance >= x` guard.
- Unique business key (email, username, order number) enforced only by a pre-check query, not a `UNIQUE` index.
- Soft-deleted rows still visible because one query forgot `deleted_at IS NULL`.
- Firestore rule `allow read, write: if request.auth != null;` — any signed-in user can read/write everyone's data.
- Supabase table without RLS enabled, or RLS enabled with a `USING (true)` policy.
- ORM model says a field is required; the column is nullable and contains NULLs from older code.
- Migration drops/renames a column the running app still reads (deploy ordering hazard).
- File uploaded to storage, DB insert fails, file never cleaned up (or the reverse).

## Evidence to look for

- Migration files / schema definitions next to the queries that depend on them.
- The exact security rule or policy text, and the client query it governs.
- The sequence of reads and writes in a handler and where the transaction boundary is (or is not).
- Which credential each component uses (anon key vs service key, app user vs superuser).

## How to validate

- For races: identify the two concurrent operations and the interleaving that breaks the invariant; check for locks, `SELECT ... FOR UPDATE`, conditional updates, unique constraints, or idempotency keys.
- For rules/RLS: evaluate the rule against a concrete request (who, which document, which operation). If emulators or a local DB already exist and the user permits, a rules unit test is strong evidence.
- For schema drift: compare migration DDL to model/type definitions field by field.

## Questions to ask

- What invariant must always hold here? What enforces it if two requests arrive at once?
- If step 2 fails, what state is step 1 left in?
- Which role does this connection use, and could it be narrower?
- Can a user change the tenant/owner ID they send?

## Common false positives

- Read-modify-write inside a serializable transaction or with a proper row lock.
- Missing foreign keys in databases that do not support them (some planetscale/Vitess setups) when the app compensates — still worth an Informational note.
- Firestore rules that look permissive at the top level but are overridden by stricter nested matches — read the whole file; note that Firestore rules are OR-ed (any `allow` that matches grants access).
- RLS bypass by server code using the service role *by design* — fine if that code performs its own authorization.

## Stack-specific considerations

- **PostgreSQL / MySQL**: see [stacks/sql-databases.md](stacks/sql-databases.md).
- **MongoDB / Redis**: see [stacks/nosql.md](stacks/nosql.md).
- **Firebase / Firestore / Storage**: see [stacks/firebase.md](stacks/firebase.md).
- **Supabase**: see [stacks/supabase.md](stacks/supabase.md).
- **ORMs**: Prisma (`$transaction`, `@unique`, `$queryRawUnsafe`), Sequelize (`transaction` option omitted), TypeORM (`synchronize: true` in production), Django ORM (`select_for_update`, `atomic`), SQLAlchemy (session scope per request), Eloquent (`DB::transaction`, `lockForUpdate`), JPA (`@Transactional` on private/self-invoked methods is ignored), GORM (zero-value updates skipped by `Updates(struct)`).
