# Containers and CI Guide: Docker and GitHub Actions

## Docker

- **Base images**: unpinned (`latest`), EOL runtime versions, full OS images where slim/distroless suffice. Digest pinning (`@sha256:`) is strongest; tags are acceptable with an update process.
- **User**: no `USER` instruction → runs as root. Note severity depends on what else is exposed; often Low/Medium.
- **Secrets**: `ENV`/`ARG` with secrets (visible in `docker history`); `COPY .env`; secrets fetched in a `RUN` step and left in a layer. Use BuildKit `--mount=type=secret`.
- **Build context**: `.dockerignore` missing or not excluding `.git`, `.env*`, `node_modules`, credentials, test data.
- **Multi-stage**: build tools and dev dependencies shipped in the final image.
- **Installs**: `npm install` vs `npm ci`; `pip install` without pinned versions/hashes; `apt-get` without `--no-install-recommends` and cleanup (size, not security).
- **Runtime**: `HEALTHCHECK`; `EXPOSE` of debug ports; `CMD` running dev servers (`npm run dev`, `flask run --debug`) in production images.
- **Compose**: `privileged: true`, `network_mode: host`, mounting `/var/run/docker.sock` (container escape = host root), databases with default passwords published on `0.0.0.0`. Distinguish local-dev compose files from production.

## GitHub Actions

- **Triggers**:
  - `pull_request_target` and `workflow_run` run with base-repo secrets and write tokens. Checking out and executing PR head code in these is critical (“pwn request”).
  - `issue_comment` triggers that run commands from comments — check author association gating.
- **Script injection**: `${{ github.event.issue.title }}`, `.body`, `.pull_request.title`, `.head_ref`, `.comment.body`, `.commits[*].message`, `.review.body`, `.pages[*].page_name` interpolated directly in `run:` or `actions/github-script` `script:`. Safe pattern: pass via `env:` and reference `"$VAR"`.
- **Permissions**: top-level `permissions:` absent (token permissions then come from repo/org defaults) or `write-all`. Least privilege per job.
- **Third-party actions**: pinned by full commit SHA vs mutable tag/branch. Unpinned actions with access to secrets are a supply-chain risk.
- **Secrets**: echoed to logs, passed to untrusted actions, used in steps that run PR code; `secrets: inherit` in reusable workflows.
- **Self-hosted runners** on public repos — untrusted PRs execute on your infrastructure.
- **OIDC**: cloud role trust policies (in IaC) should restrict `sub` to the repo and branch/environment.
- **Artifacts and caches**: cache poisoning from PR workflows; artifacts containing secrets or `.env`.
- **Deployment**: `environment:` with protection rules for production; deploy jobs gated on tests (`needs:`); `continue-on-error: true` on tests.

## False positives

- `pull_request_target` used only for labeling/commenting without checkout of PR code.
- Actions from GitHub's own `actions/*` org pinned to major tags — lower risk than unknown third parties (still note if policy requires SHA pinning).
- Root containers in dev-only compose files.
