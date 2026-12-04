# Configuration Checklist

Category code: `CFG`. Covers application configuration, environment variables, secrets handling, and framework settings. Deployment pipelines and infrastructure are in [deployment.md](deployment.md).

## What to investigate

1. **Environment variables** — the full set read by the code vs the set documented (`.env.example`, README, deployment config). Missing, misspelled, unused, or defaulted-insecurely variables.
2. **Secrets management** — where secrets live (env, secret manager, committed files), whether `.env` files are gitignored, whether any secret is committed (current tree *and* note if history scan is out of scope).
3. **Client exposure** — variables with public prefixes (`NEXT_PUBLIC_`, `VITE_`, `REACT_APP_`, `PUBLIC_`, `EXPO_PUBLIC_`, `NUXT_PUBLIC_`) that contain secrets.
4. **Insecure defaults** — `DEBUG=True`, development mode in production builds, default admin credentials, `secret = process.env.SECRET || 'changeme'`.
5. **Framework security settings** — CORS, CSP, cookie flags, `ALLOWED_HOSTS`, trusted proxies, session lifetimes, HTTPS redirects.
6. **Feature flags** — dangerous flags enabled by default; flags that disable auth or validation.
7. **Environment parity** — different behavior in dev/staging/prod that hides bugs (e.g. auth disabled locally, rules emulator differing from deployed rules).
8. **Config validation at startup** — does the app fail fast when required config is missing, or run in a broken/insecure state?

## Why it matters

Configuration errors convert safe code into unsafe deployments: a fallback secret, a debug flag, or a public env prefix is enough to expose everything.

## Common failure patterns

- `JWT_SECRET || 'secret'` fallback → forgeable tokens when the env var is missing.
- `NEXT_PUBLIC_SUPABASE_SERVICE_ROLE_KEY` or `VITE_OPENAI_API_KEY` → secret shipped to every browser.
- `.env` committed; `.env.example` contains real values.
- `cors({ origin: true, credentials: true })` or `Access-Control-Allow-Origin: *` with credentials.
- Django `DEBUG = True` / `ALLOWED_HOSTS = ['*']` in the production settings module.
- Code reads `STRIPE_WEBHOOK_SECRET`, deployment config defines `STRIPE_WEBHOOK_SIGNING_SECRET`.

## Evidence to look for

- Every `process.env.X` / `os.environ[...]` / `getenv` / `env()` usage (grep), compared with `.env.example` and deployment config.
- `.gitignore` coverage of env and credential files.
- Output of `scripts/detect-secrets` — redacted, then verified by reading context.

## How to validate

- For a fallback secret: show the fallback, show which environments may lack the variable (e.g. not in deployment config), and what the secret protects.
- For client exposure: confirm the variable is actually referenced in client code (bundlers only inline referenced variables).
- For committed secrets: decide if it is a real credential vs placeholder/test value (format, entropy, naming, file location). Never print it. Recommend rotation, not just deletion — a committed secret must be considered compromised.

## Questions to ask

- What happens if this variable is unset in production?
- Which of these values end up in the browser bundle?
- Is there a single documented list of required configuration?
- Do the deployed security settings match what is in the repository?

## Common false positives

- Public-by-design keys (Firebase web `apiKey`, Supabase anon key, Stripe publishable key, Sentry DSN).
- Fallbacks used only in test configuration.
- `.env.example` with obvious placeholders (`your-key-here`, `xxx`, `changeme`, `<...>`).
- `DEBUG=True` in a settings file that is only for local development (confirm how the production settings module is selected).

## Stack-specific considerations

- **Next.js**: only `NEXT_PUBLIC_*` is inlined into client bundles; but any server module imported by a client component can leak values via props.
- **Vite / CRA / Expo**: prefixed variables are inlined at build time — rotating requires a rebuild.
- **Django**: `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `SECURE_*` settings.
- **Laravel**: `APP_DEBUG`, `APP_KEY`, `config:cache` meaning `env()` outside config files returns null.
- **Spring**: `application-*.yml` profiles; actuator exposure (`management.endpoints.web.exposure.include=*`).
- **Firebase**: `firebase.json`, `.firebaserc` project aliases (deploying to the wrong project), Functions secrets vs runtime config.
- **Cloudflare**: `wrangler.toml` `vars` are plaintext; secrets belong in `wrangler secret`. See [stacks/cloud-edge.md](stacks/cloud-edge.md).
