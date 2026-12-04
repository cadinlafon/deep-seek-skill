# Architecture and Maintainability Checklist

Category code: `ARC`. Architecture findings must still point to concrete code and a concrete consequence. "This could be cleaner" is not a finding.

## What to investigate

1. **Layering** — do UI, business logic, data access, and integrations have clear boundaries? Is business logic duplicated in route handlers, components, and database triggers?
2. **Single sources of truth** — pricing, permissions, validation, feature flags, configuration. Count the places each is defined.
3. **Coupling** — modules reaching into each other's internals, circular imports, god objects/files, shared mutable singletons.
4. **Trust-boundary placement** — security decisions made on the client, or in code that runs in the wrong environment.
5. **Error and data contracts** — consistent error types/shapes across the codebase; consistent DTOs.
6. **Extensibility hazards** — adding a new role, tenant, payment method, or locale requires editing many unrelated files.
7. **Dead and abandoned code** — unused modules, legacy endpoints still routed, feature flags permanently on/off.
8. **Size and complexity hot spots** — files or functions so large that defects hide in them (use as a lead, then look for actual defects).

## Why it matters

Poor architecture is the root cause behind many concrete bugs: a permission check implemented three times will eventually differ; a price computed on the client will eventually be trusted. Architecture findings are most valuable when they explain *why* several other findings exist.

## Common failure patterns

- Authorization logic in each route instead of one policy layer; one route forgot.
- Same validation rules defined separately in frontend and backend, now inconsistent.
- Database access from UI components (client-side SDKs) for operations that need server-side invariants.
- Circular dependency that forces lazy imports or causes `undefined` at module load.
- A `utils` module that everything imports and that imports everything.
- Old API versions still mounted and unmaintained.
- Environment checks (`if (process.env.NODE_ENV === 'development')`) scattered through business logic.

## Evidence to look for

- The N locations implementing the same concern, with line references, and where they differ.
- Import graphs or cycles (`madge`, `pydeps`, `go list` if already installed; otherwise read imports).
- A concrete change scenario and the files it would touch.
- Findings from other categories that share this root cause.

## How to validate

- Show divergence, not just duplication: two implementations that produce different results for the same input are a bug; two identical ones are a maintainability risk (usually Low/Informational).
- Confirm dead code is truly unreachable (not referenced via dynamic import, reflection, routing config, or a separate deployment).

## Questions to ask

- Where is the one place I would change this rule? Is there one?
- If this module were deleted, what breaks? (Nothing → dead code.)
- What does the client decide that the server should?
- Which findings in this audit share this structural cause?

## Common false positives

- Deliberate duplication across deployment boundaries (e.g. an edge function and a server with intentionally separate code).
- Framework-imposed structure (Next.js `app/` conventions, Django apps) that looks unusual but is idiomatic.
- Large generated files.
- Style preferences with no defect or risk attached — do not report.

## Stack-specific considerations

- **Next.js / Nuxt / SvelteKit**: boundary between server and client components/modules; secrets or server-only modules imported into client code (`server-only` package, `.server.ts` conventions).
- **Monorepos**: shared packages versioned inconsistently; apps depending on each other's internals.
- **Microservices**: duplicated domain models drifting across services; synchronous call chains creating cascading failures.
- **Serverless**: shared state assumed across invocations; cold-start-heavy initialization.
- **Firebase / Supabase**: business invariants enforced only in client code instead of rules, RLS, triggers, or server functions.
