# Dependencies and Supply-Chain Checklist

Category code: `DEP`. Run `scripts/dependency-audit` first; treat its output as leads.

## What to investigate

1. **Known vulnerabilities** — advisories from the package manager's audit (`npm audit`, `pnpm audit`, `yarn npm audit`, `pip-audit`, `cargo audit`, `govulncheck`, `composer audit`, `bundle-audit`).
2. **Reachability** — is the vulnerable function/module actually used, in production code, with attacker-influenced input?
3. **Lockfiles** — present, committed, consistent with the manifest; one package manager per project (no mixed `package-lock.json` + `yarn.lock`).
4. **Version pinning** — wildcard or `latest` ranges; git/URL dependencies without a pinned commit.
5. **Install-time code** — `postinstall` scripts in dependencies and in the project itself.
6. **Provenance and trust** — typosquat-like names, packages with very low adoption doing sensitive work, abandoned packages, dependencies pulled from personal forks.
7. **Runtime vs dev** — production-relevant packages in `devDependencies` (or vice versa, bloating images).
8. **End-of-life runtimes** — Node, Python, PHP, Java, Go versions past end of life in `engines`, `.nvmrc`, `Dockerfile`, CI matrices.
9. **Vendored code** — copied libraries without version information or license.
10. **License compatibility** — only if the user asks or the project states a license policy.

## Why it matters

Most applications are mostly dependencies. A reachable vulnerable dependency is a vulnerability in the app; an unreachable one is maintenance noise. Supply-chain attacks target install scripts and unpinned versions.

## Common failure patterns

- Lockfile not committed; CI resolves different versions than development.
- `"some-lib": "*"` or `"latest"`.
- `pip install -r requirements.txt` with unpinned requirements in a Dockerfile.
- Critical advisory in a transitive dependency of a dev-only tool reported as Critical for the app (over-reporting).
- Real reachable advisory dismissed because "it's transitive" (under-reporting).
- GitHub Actions referenced by mutable tag (`@v3`, `@main`) — see [deployment.md](deployment.md).

## Evidence to look for

- Advisory ID (GHSA/CVE), affected range, installed version (from lockfile), fixed version.
- Import sites of the affected package and whether the vulnerable API is called.
- Dependency path (direct vs transitive, prod vs dev).

## How to validate

- Map each advisory to: installed version (lockfile) → affected range → dependency type → usage in code. Only then assign severity.
- Severity for the app ≠ CVSS of the advisory. Adjust for reachability and deployment context, and explain the adjustment.
- **Outdated ≠ vulnerable.** Report outdated packages separately (Informational/Low) unless there is a specific advisory or EOL risk.
- Never run `npm audit fix`, `pip install --upgrade`, or similar during an audit.

## Questions to ask

- Is this package shipped to production or only used in tooling?
- Does our code call the vulnerable function, with input an attacker controls?
- Would `npm ci` / `pip install` on a clean machine produce the same tree?
- Who maintains this package, and when was it last released?

## Common false positives

- Advisories in dev-only tooling with no exposure to untrusted input (report Informational with the reasoning, or omit).
- ReDoS advisories in libraries only used on trusted, build-time input.
- "Outdated" flags for packages with no relevant changes.
- Advisories already resolved via `overrides` / `resolutions` — check the lockfile, not just the manifest.

## Stack-specific considerations

- **npm/pnpm/yarn**: `overrides`/`resolutions`; `npm audit --omit=dev` to focus on production; workspaces mean multiple manifests.
- **Python**: `requirements*.txt`, `poetry.lock`, `uv.lock`, `Pipfile.lock`; `pip-audit` reads the environment or a requirements file.
- **Go**: `govulncheck` performs call-graph reachability analysis — weigh its output higher than plain advisory matching.
- **Rust**: `cargo audit` uses RustSec; also check `cargo deny` config if present.
- **PHP**: `composer audit` (Composer ≥ 2.4).
- **Java**: Maven/Gradle have no built-in audit; OWASP Dependency-Check or Dependabot alerts may be configured — use them only if already present.
- **Docker**: base image tags and OS packages are dependencies too — see [stacks/containers-ci.md](stacks/containers-ci.md).
