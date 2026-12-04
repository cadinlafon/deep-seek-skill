# Deployment and CI/CD Checklist

Category code: `CFG` (shares the Configuration and Deployment category). Covers containers, CI/CD pipelines, hosting configuration, and infrastructure-as-code in the repository.

## What to investigate

1. **CI/CD workflows** — triggers, permissions, secret usage, third-party actions, deployment gating, branch protections implied by workflows.
2. **Untrusted input in CI** — workflows triggered by forks/PRs that run with secrets or write permissions; untrusted event fields interpolated into shell.
3. **Containers** — base image, user (root?), secrets baked into layers, build context leaking files, health checks, exposed ports.
4. **Hosting config** — `firebase.json`, `vercel.json`, `netlify.toml`, `wrangler.toml`, `app.yaml`, `fly.toml`, `render.yaml`, Kubernetes manifests, Terraform: headers, redirects, rewrites, public paths, function regions/limits.
5. **Infrastructure-as-code** — public buckets, open security groups, over-broad IAM, unencrypted storage, public databases.
6. **Build reproducibility** — lockfile-based installs (`npm ci`, `--frozen-lockfile`), pinned tool versions.
7. **Release safety** — migrations run before/after deploy, rollback path, environment separation (staging vs production projects/credentials).
8. **Source maps and debug artifacts** — shipped publicly when they should not be (judgment call; usually Low/Informational).

## Why it matters

CI pipelines hold the keys to production. A workflow that runs untrusted PR code with secrets is a direct path to compromise. Misconfigured hosting can expose files or disable security headers regardless of application code.

## Common failure patterns

- `on: pull_request_target` + `actions/checkout` of the PR head + running its scripts → secrets exposed to forks.
- `run: echo "${{ github.event.issue.title }}"` → shell injection via issue titles.
- Workflow `permissions:` not set (defaults may be write-all depending on repo/org settings), or set to `write-all`.
- Third-party actions pinned to mutable tags instead of commit SHAs (supply-chain risk; usually Low/Medium).
- `COPY . .` in Dockerfile with no `.dockerignore` → `.env`, `.git` in image.
- `ARG`/`ENV` used for secrets → visible in image history.
- Container runs as root with no need.
- Storage bucket or Firebase Hosting serving a directory that contains private files.
- Deploy job runs on every push to any branch.

## Evidence to look for

- Workflow YAML: `on:`, `permissions:`, `uses:`, `run:` lines with `${{ }}` expressions, `secrets.*` usage, environment protection.
- Dockerfile instructions and `.dockerignore`.
- Hosting config files and IaC resources with their access settings.

## How to validate

- For CI injection: identify the attacker-controlled context field (`github.event.*.title`, `.body`, `.head_ref`, `.label.name`, commit messages) and confirm it is interpolated directly into `run:` rather than passed through `env:`.
- For `pull_request_target`: confirm whether untrusted code is checked out *and executed* in the same job that has secrets.
- Do not trigger workflows, build images, or deploy during an audit.

## Questions to ask

- Who can trigger this workflow, and what can the workflow access?
- What in the build context ends up in the final artifact?
- What runs in production that is not described in this repository? (Record as a limitation.)

## Common false positives

- `pull_request_target` workflows that only label or comment and never check out PR code.
- `${{ }}` interpolation of trusted values (`github.sha`, `secrets.*`, `inputs.*` on `workflow_dispatch` restricted to maintainers — still mildly risky).
- Root containers in local development compose files only.

## Stack-specific considerations

- **GitHub Actions / Docker**: see [stacks/containers-ci.md](stacks/containers-ci.md).
- **Cloudflare, Vercel, Netlify, Firebase Hosting, AWS, GCP, Azure**: see [stacks/cloud-edge.md](stacks/cloud-edge.md).
