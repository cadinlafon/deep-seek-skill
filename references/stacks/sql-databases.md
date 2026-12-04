# SQL Databases Stack Guide

Covers PostgreSQL, MySQL/MariaDB, SQLite, and common ORMs.

## Security

- **Parameterization**: every value from a request goes through placeholders (`$1`, `?`, `:name`) or a query builder. Identifiers (column/table names, `ORDER BY` direction) cannot be parameterized — they must come from an allowlist.
- **ORM raw escape hatches**: Prisma `$queryRawUnsafe`/`$executeRawUnsafe` (the tagged `$queryRaw\`\`` form is safe), Sequelize `sequelize.query` with replacements absent, TypeORM `query()`/`createQueryBuilder().where(string)`, Knex `.raw` without bindings, SQLAlchemy `text()` with f-strings, Django `.raw/.extra/RawSQL`, Eloquent `*Raw`, GORM `Raw/Where(string)`.
- **Privileges**: application connects as superuser/owner; migrations and runtime share a role; `GRANT ALL`.
- **Postgres RLS**: if used outside Supabase, check `FORCE ROW LEVEL SECURITY` for table owners and the role the app uses (`BYPASSRLS`).
- **Connection security**: `sslmode=disable` / `ssl: false` in production connection strings; credentials in URLs committed to the repo.
- **MySQL**: `LOAD DATA LOCAL INFILE` enabled in client config; `multipleStatements: true` in mysql/mysql2 widens injection impact.

## Data integrity

- Constraints: `UNIQUE` for business keys, `FOREIGN KEY` with intended `ON DELETE`, `NOT NULL`, `CHECK (amount >= 0)`.
- Money: `NUMERIC`/`DECIMAL` or integer minor units, not `FLOAT`/`REAL`/`DOUBLE`.
- Time: Postgres `timestamptz` vs `timestamp` (without zone); MySQL `DATETIME` vs `TIMESTAMP` (2038, zone conversion).
- Transactions: read-modify-write needs `SELECT ... FOR UPDATE`, `SERIALIZABLE`, or atomic `UPDATE ... SET x = x - $1 WHERE x >= $1`. Check the rows-affected count.
- Upserts: `ON CONFLICT` / `ON DUPLICATE KEY UPDATE` targeting the right constraint.
- MySQL: `utf8` is 3-byte (emoji fails) — use `utf8mb4`; strict mode off silently truncates data.
- Migrations: compare to ORM models; destructive changes without expand/contract; `ALTER TABLE` locking on large tables; non-concurrent index creation on hot Postgres tables.

## Performance

- Indexes for `WHERE`/`JOIN`/`ORDER BY` columns of frequent queries; foreign key columns are not auto-indexed in Postgres.
- `LIKE '%term%'` on large tables; `OFFSET` pagination at depth.
- Pool sizing vs serverless concurrency (use a pooler: PgBouncer, Supavisor, RDS Proxy, Prisma Accelerate/Data Proxy).

## False positives

- Template-literal SQL in libraries where the template tag parameterizes (`sql\`...\`` from `postgres`, `@vercel/postgres`, `slonik`, Prisma `$queryRaw`).
- String concatenation of constant fragments only.
