# Frontend Stack Guide

Covers React, Next.js, Vue, Nuxt, Angular, Svelte/SvelteKit, and vanilla JavaScript/TypeScript.

**Core principle:** the browser is attacker-controlled. Anything the frontend checks (permissions, prices, feature flags, validation) must be re-checked on the server or by database rules. A frontend-only check is a UX feature, not a control.

## Security

| Framework | Raw-HTML sinks (XSS if fed user data) | Other sinks |
|---|---|---|
| React | `dangerouslySetInnerHTML` | `href`/`src` with `javascript:` URLs (React warns but older versions render), `ref.current.innerHTML` |
| Vue | `v-html`, render functions with `innerHTML` | `:href` with user URLs |
| Angular | `[innerHTML]` (sanitized by default), `bypassSecurityTrust*` (disables sanitization) | `ElementRef.nativeElement.innerHTML` |
| Svelte | `{@html ...}` | `href` with user URLs |
| Vanilla | `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval`, `new Function`, `setTimeout(string)` | `location = userInput` |

- Markdown renderers (`marked`, `markdown-it`, `react-markdown` with `rehype-raw`) can output raw HTML — check sanitization (DOMPurify config, `skipHtml`, `allowedElements`).
- `postMessage` handlers must check `event.origin`.
- Tokens in `localStorage` are readable by any XSS; note as context for XSS severity, not a standalone critical finding.
- Open redirects: `router.push(searchParams.get('next'))` without validating same-origin.

## Next.js specifics

- **Server Actions** (`'use server'`) and **Route Handlers** (`app/**/route.ts`) are public HTTP endpoints. Each needs authentication and authorization inside the function. Hiding the button is not protection.
- **Middleware** (`middleware.ts`): check `config.matcher` covers every protected path; matchers that exclude `/api` or static-looking paths are common gaps. Middleware alone should not be the only authorization layer.
- Server components can pass secrets to client components through props — check what is serialized.
- `NEXT_PUBLIC_*` values are in the client bundle.
- `getServerSideProps`/server components fetching with user-supplied URLs → SSRF.
- Image optimization `remotePatterns` set to `**` can be abused as an open proxy.
- Pages Router API routes (`pages/api/*`) have no CSRF protection by default for cookie sessions.

## Nuxt / SvelteKit

- Nuxt `server/api/*` and SvelteKit `+server.ts`, `+page.server.ts` `actions` are server endpoints — audit like backend routes.
- SvelteKit `hooks.server.ts` `handle` is where auth usually lives; check it covers all routes. Form actions have built-in origin checking (`csrf.checkOrigin`) — check it hasn't been disabled.
- `$env/static/public` / `NUXT_PUBLIC_*` are public.

## Bugs and logic

- React: effect dependency arrays, cleanup functions, stale closures in callbacks/intervals, `key={index}` with reorderable lists, state updates batching assumptions, race between overlapping fetches (no abort/ignore flag).
- Vue: losing reactivity via destructuring, `watch` without `deep` on nested objects, mutating props.
- Angular: unsubscribed observables, `async` pipe vs manual subscribe, `OnPush` with mutation.
- Svelte: reactive statement ordering (`$:`), stores not unsubscribed outside components; Svelte 5 runes `$state` deep vs raw.
- Forms: double-submit (button not disabled while pending), client-only validation, number inputs returning strings.

## Performance

- Bundle: large libraries imported wholesale (`lodash`, `moment`, icon packs), server-only packages pulled into client bundles.
- Rendering: unmemoized context values, large lists without virtualization, expensive computations in render.
- Data: request waterfalls (sequential awaits), refetch on every render, no caching layer.

## Accessibility

See [../accessibility.md](../accessibility.md). Check lint plugins (`eslint-plugin-jsx-a11y`, `eslint-plugin-vuejs-accessibility`, `@angular-eslint/template` a11y rules, Svelte compiler warnings) and whether rules are disabled.

## False positives

- `dangerouslySetInnerHTML` with output from a trusted build-time source (MDX compiled at build, sanitized CMS output — verify the sanitizer).
- Angular `[innerHTML]` without `bypassSecurityTrust*` (Angular sanitizes).
- Public Firebase/Supabase anon config in client code.
