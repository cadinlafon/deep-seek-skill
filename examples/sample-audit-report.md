# Deep Seek Audit Report — notes-app (fictional example)

| | |
|---|---|
| **Target** | notes-app/ (entire repository) |
| **Mode** | Full Audit |
| **Depth** | Deep |
| **Commit** | 0000000 (example) |
| **Date** | 2026-12-04 |
| **Auditor** | Coding agent using the Deep Seek skill |

**Scope:** Fictional Next.js 14 + Supabase note-taking app, created to illustrate the report format. All code, paths, and findings are invented for this example. Excluded: node_modules/, .next/, public/vendor/.

> Deep Seek reports what was reviewed and what was found. It does not certify that the software is secure or free of defects.

## Executive summary

The application's core authorization model relies on Supabase Row Level Security, but two of the five tables reachable with the public anon key either lack RLS or have a policy that does not restrict updates. Combined with a server route that trusts a client-supplied owner ID, any caller holding the public anon key can read share records and gain write access to other users' notes. These issues are confirmed by tracing the client queries to the policies in the migrations.

Separately, the Stripe webhook handler is not idempotent, so a redelivered event can grant a subscription twice, and the share-link endpoint has no rate limit. Dependency and configuration hygiene is otherwise good: lockfiles are committed, no live secrets were found in the working tree, and the service-role key is only referenced server-side.

The highest-leverage fix is to enable RLS on note_shares and add WITH CHECK clauses to the notes update policy (DS-DATA-001, DS-SEC-001), then remove the client-supplied ownerId from the share route (DS-SEC-002).

## Statistics

- **Findings:** 5 (5 open)
- **Unverified concerns:** 1
- **Categories completed:** 11 of 12 in scope (91.7%)
- **Files reviewed:** 12 · **excluded:** 3
- **Tools executed:** 5 · **test runs:** 1

### Findings by severity

| Severity | Count |
|---|---|
| Critical | 1 |
| High | 2 |
| Medium | 1 |
| Low | 1 |
| Informational | 0 |

### Findings by category

| Category | Count |
|---|---|
| Security (`SEC`) | 2 |
| Data integrity and database security (`DATA`) | 1 |
| API and external integrations (`API`) | 1 |
| Operational reliability and error handling (`OPS`) | 1 |

### Finding index

| ID | Severity | Confidence | Status | Title | Location |
|---|---|---|---|---|---|
| [DS-DATA-001](#ds-data-001) | Critical | High | Confirmed | note_shares table has Row Level Security disabled | `supabase/migrations/20260310_shares.sql:1-9` |
| [DS-SEC-001](#ds-sec-001) | High | High | Confirmed | notes UPDATE policy lacks WITH CHECK, allowing ownership transfer | `supabase/migrations/20260301_notes.sql:30-32` |
| [DS-SEC-002](#ds-sec-002) | High | High | Confirmed | Share route trusts client-supplied ownerId | `src/app/api/share/route.ts:11-24` |
| [DS-API-001](#ds-api-001) | Medium | High | Confirmed | Stripe webhook is not idempotent | `src/app/api/stripe/webhook/route.ts:28-41` |
| [DS-OPS-001](#ds-ops-001) | Low | Medium | Confirmed | Share-link endpoint has no rate limiting | `src/app/api/share/route.ts:11` |

## Root causes

- **Authorization split between RLS and route handlers without a single owner** — Some tables rely on RLS, some on route-level checks, and one on neither. There is no documented rule for which layer is authoritative. (findings: DS-DATA-001, DS-SEC-001, DS-SEC-002)

## Findings

### DS-DATA-001

**note_shares table has Row Level Security disabled**

| Severity | Confidence | Category | Status |
|---|---|---|---|
| Critical | High | Data integrity and database security | Confirmed |

**Location:** `supabase/migrations/20260310_shares.sql:1-9`, `src/lib/shares.ts:14-18`

**Evidence:**

```sql
create table public.note_shares (
  id uuid primary key default gen_random_uuid(),
  note_id uuid references public.notes(id) on delete cascade,
  shared_with uuid references auth.users(id),
  permission text not null default 'read'
);
-- no `alter table ... enable row level security` in this or any later migration
```

**Explanation:** note_shares is in the exposed public schema and RLS is never enabled for it (searched all 14 migrations for 'note_shares'). The browser client queries it directly with the anon key in src/lib/shares.ts.

**Trigger conditions:** Any visitor with the public anon key (shipped in the client bundle) calls the REST endpoint /rest/v1/note_shares, or uses supabase-js from the browser console.

**Impact:** Anyone can list every share record and insert rows granting themselves 'write' permission on any note, which the notes RLS policy then honors.

**Recommended remediation:** Enable RLS on note_shares and add policies: SELECT where shared_with = auth.uid() or the caller owns the note; INSERT/DELETE only by the note owner. Add a pgTAP test covering cross-user access.

**Verification performed:** Read all migrations; confirmed no ENABLE ROW LEVEL SECURITY for note_shares. Traced the client query in src/lib/shares.ts:14-18 to the anon client. Confirmed the notes SELECT policy (20260301_notes.sql:22) grants access via note_shares. Did not execute requests against any deployed project.

**Root cause:** Authorization split between RLS and route handlers without a single owner

### DS-SEC-001

**notes UPDATE policy lacks WITH CHECK, allowing ownership transfer**

| Severity | Confidence | Category | Status |
|---|---|---|---|
| High | High | Security | Confirmed |

**Location:** `supabase/migrations/20260301_notes.sql:30-32`

**Evidence:**

```sql
create policy "owners can update" on public.notes
  for update using (owner_id = auth.uid());
```

**Explanation:** Without a WITH CHECK clause, Postgres applies the USING expression to the old row only. A user can update one of their own notes and set owner_id to another user's ID.

**Trigger conditions:** Authenticated user sends PATCH /rest/v1/notes?id=eq.<own note> with body {"owner_id": "<victim uuid>"}.

**Impact:** Users can plant notes into other users' accounts (content injection, phishing inside the app) and evade per-user quotas.

**Recommended remediation:** Add `with check (owner_id = auth.uid())` to the policy, or revoke UPDATE on the owner_id column from the authenticated role.

**Verification performed:** Read the policy and Postgres RLS semantics for UPDATE. Not reproduced against a database; a local Supabase stack was not running and the user did not request one.

### DS-SEC-002

**Share route trusts client-supplied ownerId**

| Severity | Confidence | Category | Status |
|---|---|---|---|
| High | High | Security | Confirmed |

**Location:** `src/app/api/share/route.ts:11-24`

**Evidence:**

```ts
export async function POST(req: Request) {
  const { noteId, ownerId, email } = await req.json();
  const admin = createAdminClient(); // service role, bypasses RLS
  const { data: note } = await admin
    .from('notes').select('id').eq('id', noteId).eq('owner_id', ownerId).single();
  if (!note) return Response.json({ error: 'not found' }, { status: 404 });
  await admin.from('note_shares').insert({ note_id: noteId, shared_with: await lookupUser(email), permission: 'write' });
  return Response.json({ ok: true });
}
```

**Explanation:** The route uses the service-role client (bypassing RLS) and checks ownership against ownerId from the request body instead of the authenticated session. There is no session lookup anywhere in the handler.

**Trigger conditions:** Any caller (authentication is not required) POSTs {noteId, ownerId, email} where ownerId is the real owner (discoverable from note_shares, see DS-DATA-001).

**Impact:** Attacker grants themselves write access to any note.

**Recommended remediation:** Derive the user from the session (`const { data: { user } } = await createServerClient().auth.getUser()`), return 401 when absent, and compare note.owner_id to user.id. Remove ownerId from the request contract and the client call in src/components/ShareDialog.tsx:40.

**Verification performed:** Traced ShareDialog.tsx:40 → POST /api/share → service-role insert. Checked src/middleware.ts: its matcher is ['/dashboard/:path*'] and does not cover /api. No other auth layer found.

### DS-API-001

**Stripe webhook is not idempotent**

| Severity | Confidence | Category | Status |
|---|---|---|---|
| Medium | High | API and external integrations | Confirmed |

**Location:** `src/app/api/stripe/webhook/route.ts:28-41`

**Evidence:**

```ts
case 'checkout.session.completed': {
  const s = event.data.object as Stripe.Checkout.Session;
  await admin.from('subscriptions').insert({
    user_id: s.client_reference_id, plan: 'pro', credits: 500,
  });
  break;
}
```

**Explanation:** Signature verification is correct (lines 12-19 use the raw body). However, event.id is never recorded and subscriptions has no unique constraint on user_id or the checkout session ID, so redelivered events insert additional rows with additional credits.

**Trigger conditions:** Stripe redelivers an event after a timeout or 5xx response (documented at-least-once delivery), or an operator replays it from the dashboard.

**Impact:** Duplicate subscriptions and doubled credits; billing state diverges from Stripe.

**Recommended remediation:** Store processed event IDs (unique constraint) or upsert on a unique stripe_checkout_session_id column; return 200 for already-processed events.

**Verification performed:** Read handler and subscriptions migration (no unique constraints besides id). Did not send test events.

### DS-OPS-001

**Share-link endpoint has no rate limiting**

| Severity | Confidence | Category | Status |
|---|---|---|---|
| Low | Medium | Operational reliability and error handling | Confirmed |

**Location:** `src/app/api/share/route.ts:11`

**Evidence:**

```ts
export async function POST(req: Request) {
```

**Explanation:** Each call sends an invitation email through Resend (lookupUser → sendInvite). No rate limiting exists in the route, middleware, or vercel.json.

**Trigger conditions:** Scripted repeated POSTs.

**Impact:** Email quota exhaustion and potential use as a spam relay to arbitrary addresses.

**Recommended remediation:** Add per-user and per-IP rate limits (e.g. Upstash Ratelimit or a Postgres-backed counter) after fixing authentication in DS-SEC-002.

**Verification performed:** Searched for ratelimit/rate-limit/throttle across the repo; none found. Confidence is Medium because platform-level protection (e.g. Vercel Firewall rules) is configured outside the repository and could not be checked.

## Unverified concerns

- **DS-UC-001: Possible stored XSS in note preview** (Security) — `src/components/NotePreview.tsx:22`  
  dangerouslySetInnerHTML renders the output of renderMarkdown(). The markdown library is configured with sanitize: true, but its sanitizer behavior for this version could not be confirmed from the code alone.  
  *Would confirm:* A unit test rendering known XSS payloads through renderMarkdown(), or the library's documented sanitizer guarantees for the installed version.

## Coverage

### Categories

- **Completed:** Security (`SEC`), Bugs and application logic (`BUG`), Architecture and maintainability (`ARC`), Data integrity and database security (`DATA`), API and external integrations (`API`), Performance and resource management (`PERF`), Dependencies and supply chain (`DEP`), Configuration and deployment (`CFG`), Code consistency and duplication (`CON`), Testing and coverage (`TEST`), Operational reliability and error handling (`OPS`)
- **Skipped:**
  - Accessibility and compatibility (`A11Y`): Sampled only: reviewed ShareDialog and NotePreview components; the remaining 31 components were not reviewed.

### Tools executed

| Tool | Command | Result |
|---|---|---|
| detect-stack | `python3 scripts/detect-stack notes-app` | Next.js, React, Supabase, Stripe, Resend, Vitest detected |
| detect-secrets | `python3 scripts/detect-secrets notes-app` | 0 likely secrets; 1 public-by-design (anon JWT in .env.example) |
| dependency-audit | `python3 scripts/dependency-audit notes-app --production-only` | npm audit: 0 vulnerabilities in production dependencies |
| tsc | `npx tsc --noEmit` | passed (0 errors) |
| eslint | `npm run lint` | passed with 3 warnings (unused variables) |

### Tests executed

| Command | Result |
|---|---|
| `npm test -- --run` | 41 passed, 0 failed (Vitest). No tests cover API routes or RLS policies. |

### Checks skipped

- **RLS policy tests:** No local Supabase stack running; starting one was not requested.
- **Git history secret scan:** Out of scope for this audit; working tree only.

### Files reviewed

<details><summary>12 files</summary>

- `src/app/api/share/route.ts`
- `src/app/api/stripe/webhook/route.ts`
- `src/components/NotePreview.tsx`
- `src/components/ShareDialog.tsx`
- `src/lib/shares.ts`
- `src/middleware.ts`
- `supabase/migrations/20260301_notes.sql`
- `supabase/migrations/20260310_shares.sql`
- `package.json`
- `package-lock.json`
- `vercel.json`
- `.env.example`

</details>

### Files excluded

- `node_modules/` — third-party code
- `.next/` — build output
- `public/vendor/` — vendored minified assets

## Limitations

- Supabase dashboard settings, Vercel project settings, and Stripe dashboard configuration are not in the repository and were not reviewed.
- No requests were sent to deployed environments; findings are based on code reading and local tooling.
- Accessibility was sampled rather than fully reviewed.

---
*Generated by Deep Seek 1.0.0 · audit-summary 1.0.0*
