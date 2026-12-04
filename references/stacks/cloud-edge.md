# Cloud and Edge Hosting Guide

Covers Cloudflare (Workers, Pages, R2, D1, KV), Vercel, Netlify, Firebase Hosting (see also [firebase.md](firebase.md)), AWS, GCP, Azure, Fly.io, and Render — as far as their configuration lives in the repository. Console-only settings cannot be audited from code; record them as limitations.

## Cloudflare

- **`wrangler.toml` / `wrangler.jsonc`**: `[vars]` are plaintext and committed — secrets belong in `wrangler secret put` (or `.dev.vars` locally, which must be gitignored). Check `.dev.vars` is not committed.
- **Environments**: `[env.production]` vs top-level bindings — deploying without `--env` may use dev bindings or the wrong routes. Root vs subdirectory `wrangler.toml` in monorepos: deploying from the wrong directory can overwrite a different Worker's config.
- **Workers runtime**: `ctx.waitUntil` for post-response work; CPU time limits; subrequest limits; no Node APIs unless `nodejs_compat`.
- **Auth**: Workers are public unless behind Cloudflare Access or custom auth — check each route handler. If relying on Access, verify the `Cf-Access-Jwt-Assertion` JWT in code (headers alone can be spoofed if the Worker is reachable via `workers.dev`).
- **`workers_dev = true`** exposes a `*.workers.dev` URL that may bypass zone-level WAF/Access rules.
- **D1**: SQL injection rules apply (`prepare().bind()`); **KV**: eventual consistency — not for counters or locks; **R2**: public bucket settings, presigned URL expiry; **Durable Objects** for strong consistency.
- **Pages Functions**: `_middleware.ts` coverage; `_headers` and `_redirects` files.

## Vercel

- `vercel.json` headers/rewrites/redirects; `crons` endpoints must verify `CRON_SECRET` (`Authorization: Bearer` header) or they are publicly callable.
- Environment variables per environment (Preview deployments may use production secrets → anyone with a preview URL can hit production data).
- Serverless function max duration and region vs database region (latency).
- Deployment Protection for previews is a console setting — note as limitation.

## Netlify

- `netlify.toml` headers/redirects; `_headers`, `_redirects`.
- Functions in `netlify/functions` are public endpoints; scheduled functions; background functions (`-background` suffix) for long work.
- Build environment variables vs runtime availability.

## AWS / GCP / Azure (IaC in repo)

Look at Terraform, CloudFormation/SAM, CDK, Pulumi, Serverless Framework, Bicep, `app.yaml`, `cloudbuild.yaml`.

- **Storage**: public S3 buckets/ACLs, `BlockPublicAccess` disabled; GCS `allUsers`; Azure blob public access.
- **IAM**: `Action: "*"`/`Resource: "*"`, `roles/owner`/`roles/editor` for service accounts, long-lived access keys in CI instead of OIDC.
- **Network**: security groups/firewall rules open `0.0.0.0/0` to databases, SSH, admin ports.
- **Databases**: publicly accessible RDS/Cloud SQL, unencrypted storage, no backups/retention.
- **Lambda / Cloud Functions / Cloud Run / Azure Functions**: unauthenticated invocation (`--allow-unauthenticated`, function URL `AuthType: NONE`) — fine for public APIs only if the code authenticates.
- **Secrets**: plaintext in IaC variables or state files committed (`*.tfstate` in the repo is often Critical — it contains secrets).
- **Logging**: CloudTrail/audit logs disabled in IaC.

## Fly.io / Render

- `fly.toml` / `render.yaml`: exposed services and ports, health checks, secrets referenced vs inlined, auto-stop settings affecting background jobs.

## False positives

- Public buckets intentionally serving static assets (check contents and naming).
- `--allow-unauthenticated` on services that implement their own auth.
