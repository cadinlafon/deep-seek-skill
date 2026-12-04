# Supabase Stack Guide

**Core principle:** the `anon` key is public and PostgREST exposes tables in exposed schemas (default `public`) to it. **Row Level Security policies are the authorization layer** for every table the client can reach.

## RLS and policies

Files: `supabase/migrations/*.sql`, `supabase/seed.sql`, schema dumps.

- Every table in an exposed schema should have `ALTER TABLE ... ENABLE ROW LEVEL SECURITY;`. A table without RLS is readable/writable by anyone with the anon key (subject to grants).
- RLS enabled with **no policies** = deny all (safe but may indicate broken features).
- Policies are OR-ed per command. One `USING (true)` policy for `SELECT` exposes the whole table.
- Check each command separately: `SELECT` (`USING`), `INSERT` (`WITH CHECK`), `UPDATE` (`USING` + `WITH CHECK` — without `WITH CHECK`, a user can update a row to belong to someone else), `DELETE`.
- `auth.uid()` comparisons against the correct column; `auth.role()` / `TO authenticated` alone means *any* signed-in user.
- `auth.jwt() -> 'user_metadata'` is **user-editable** — never base authorization on it. `app_metadata` is server-controlled.
- Column-level exposure: RLS is row-level; sensitive columns need separate tables, views with `security_invoker`, or column grants.
- **Views** bypass RLS by default (owner rights) unless created `WITH (security_invoker = true)` (Postgres 15+).
- **`SECURITY DEFINER` functions** exposed via RPC run as owner, bypassing RLS — check they authorize internally and set `search_path`.
- Storage: policies on `storage.objects` with bucket and path ownership checks; public buckets.

## Keys and clients

- `service_role` key bypasses RLS. It must never appear in client code, `NEXT_PUBLIC_*`/`VITE_*` variables, or mobile apps → **Critical**.
- The anon key and project URL are public by design.
- Server code using the service role must perform its own authorization.
- SSR helpers (`@supabase/ssr`): use `getUser()` (validates with the auth server) rather than trusting `getSession()` data on the server for authorization.

## Edge Functions

- Deno-based; JWT verification is on by default (`verify_jwt`) — check `supabase/config.toml` for functions with `verify_jwt = false` and confirm they authenticate otherwise (e.g. webhook signatures).
- Secrets via `Deno.env.get` / `supabase secrets`.
- CORS headers handled manually — check for `*` with credentials.

## Data integrity

- Postgres constraints, transactions — see [sql-databases.md](sql-databases.md). Client-side multi-step writes are not atomic; use RPC functions for invariants.
- Triggers on `auth.users` (e.g. `handle_new_user`) — `SECURITY DEFINER`, failure blocks sign-up.

## Validation

- `supabase test db` (pgTAP) if tests exist and local stack is running (ask first).
- Supabase's database linter (`supabase db lint`) flags missing RLS — only run if CLI and local DB are available and the user agrees.

## False positives

- Anon key in client code.
- Tables in non-exposed schemas (check `api.schemas` / `[api] schemas` in `config.toml`) without RLS.
