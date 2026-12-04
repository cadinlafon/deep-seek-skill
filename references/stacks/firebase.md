# Firebase Stack Guide

Covers Firebase Auth, Cloud Firestore, Realtime Database, Cloud Storage for Firebase, Cloud Functions, and Hosting.

**Core principle:** when clients talk to Firestore/RTDB/Storage directly, **security rules are the backend authorization layer.** Audit them as you would audit API route handlers, against the actual client queries.

## Security rules (Firestore / Storage)

Files: `firestore.rules`, `storage.rules`, `database.rules.json`; referenced from `firebase.json`.

- **Rules are OR-ed**: if any `allow` matching a path grants access, access is granted. A permissive rule on a parent wildcard or recursive match (`{document=**}`) overrides careful rules elsewhere.
- Red flags: `allow read, write: if true;`, `if request.auth != null;` on user data (any signed-in user — and sign-up is usually open — can access all data), test-mode rules with expiry dates (`request.time < timestamp.date(...)`).
- **Ownership**: compare `request.auth.uid` to the document's owner field or path segment, on `get`, `list`, `create`, `update`, `delete` separately.
- **create vs update**: on `create`, check `request.resource.data.ownerId == request.auth.uid`; on `update`, check the owner field cannot change (`request.resource.data.ownerId == resource.data.ownerId`).
- **Field-level control**: use `request.resource.data.diff(resource.data).affectedKeys().hasOnly([...])` to prevent users editing `role`, `balance`, `isAdmin`, `plan`.
- **Validation**: types, sizes, required keys (`keys().hasAll`, `hasOnly`), string lengths, list sizes.
- **`list` queries**: rules are not filters — a query must be constrained so that every possible result satisfies the rule; but `allow list` with weak conditions exposes the whole collection.
- **Roles from documents**: `get(/databases/$(database)/documents/users/$(request.auth.uid)).data.role` — confirm users cannot write their own `role` field.
- **Custom claims**: `request.auth.token.admin == true` — confirm claims are only set server-side.
- **Storage**: path-based ownership (`/users/{uid}/...` with `request.auth.uid == uid`), `request.resource.size` and `contentType` limits.
- **Validation**: if `@firebase/rules-unit-testing` tests exist and emulators are available, running them is strong evidence (with user permission).

## Client code

- Web config (`apiKey`, `authDomain`, `projectId`, ...) is **public by design** — not a secret. Check API key restrictions are a deployment concern (record as limitation).
- Service account JSON (`"type": "service_account"`, `private_key`) in the repo or client is **Critical**.
- Business invariants (prices, credits, roles) written directly from the client are only safe if rules enforce them.
- App Check: present? enforced? (defense in depth, not authorization).
- Listeners (`onSnapshot`) not unsubscribed; per-document reads in loops (cost).

## Cloud Functions

- HTTPS functions (`onRequest`) are public — verify ID tokens (`admin.auth().verifyIdToken`) and authorize.
- Callable functions (`onCall`) provide `context.auth`/`request.auth` — check it is used and authorization (not just authentication) is enforced.
- Admin SDK bypasses rules — every function that uses it must do its own authorization.
- Background triggers (`onDocumentWritten` etc.): idempotency (at-least-once delivery), infinite trigger loops (function writes to the document that triggers it), retries.
- Secrets: `defineSecret` / Secret Manager vs hardcoded values; legacy `functions.config()` is deprecated.
- CORS on `onRequest` (`cors: true` reflects any origin).

## Hosting

- `firebase.json` `hosting.public` directory — ensure it does not include source/private files; `ignore` patterns.
- Headers (CSP, HSTS), rewrites to functions, `cleanUrls`.
- `.firebaserc` aliases: deploy scripts targeting the wrong project.

## Data integrity

- Transactions/batched writes for multi-document invariants; `FieldValue.increment` for counters.
- No foreign keys — orphaned documents and subcollections (deleting a document does not delete subcollections).
- Composite index definitions (`firestore.indexes.json`) vs queries.

## False positives

- Public web `apiKey`.
- `allow read: if true` on intentionally public collections (e.g. published blog posts) — confirm nothing sensitive is stored there.
