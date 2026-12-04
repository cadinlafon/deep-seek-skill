# Accessibility and Compatibility Checklist

Category code: `A11Y`. Applies to user interfaces (web, mobile, desktop) and to compatibility (browsers, devices, runtimes). Map findings to WCAG 2.2 success criteria where applicable.

## What to investigate

1. **Semantics** — native elements (`button`, `a`, `label`, headings, landmarks) vs clickable `div`s; correct heading order; lists as lists.
2. **Keyboard access** — every interactive element reachable and operable by keyboard; visible focus; no keyboard traps; logical tab order; focus managed on route changes, modals, and dynamic content.
3. **Names and labels** — form inputs with associated labels; icon-only buttons with accessible names; images with meaningful or empty `alt`.
4. **ARIA** — used only when native semantics are insufficient; valid roles/states; `aria-*` references pointing at real IDs; no `aria-hidden` on focusable content.
5. **Dynamic content** — errors, toasts, loading states announced (`aria-live`, `role="alert"`); form errors linked to fields (`aria-describedby`, `aria-invalid`).
6. **Visual** — color contrast (text 4.5:1, large text/UI 3:1), information not conveyed by color alone, text resizable to 200%, reflow at 320 CSS px, respects `prefers-reduced-motion`.
7. **Media** — captions/transcripts; no autoplay with sound.
8. **Timing** — session timeouts with warning; no unannounced auto-advancing content.
9. **Compatibility** — browser support targets (`browserslist`) vs APIs used; polyfills; mobile viewport; runtime versions (`engines`) vs language features used; locale/RTL support if claimed.

## Why it matters

Inaccessible interfaces exclude users and create legal risk in many jurisdictions. Most issues are cheap to fix when found in code.

## Common failure patterns

- `<div onClick>` with no role, `tabIndex`, or key handler.
- `<input placeholder="Email">` with no label.
- Icon button `<button><svg/></button>` with no `aria-label`.
- Modal that doesn't trap or restore focus; background still reachable.
- `outline: none` globally with no replacement focus style.
- Form errors rendered as red text only, not announced.
- `user-scalable=no` / `maximum-scale=1` in the viewport meta.

## Evidence to look for

- Component source (JSX/templates) showing the element, its attributes, and event handlers.
- Global CSS resets affecting focus.
- Design tokens/colors to compute contrast (state the colors and computed ratio).
- Existing lint rules (`eslint-plugin-jsx-a11y`, `@angular-eslint/template` a11y rules, `vue-a11y`) and their results.

## How to validate

- Read the rendered structure (component + children) rather than a single line.
- If a dev server and an accessibility tool (axe, Lighthouse) are already available and the user permits running the app, use them; otherwise, report code-level evidence and state that runtime testing was not performed.
- Compute contrast from actual color values; do not guess from color names.

## Questions to ask

- Can I complete this flow with only a keyboard?
- What does a screen reader announce for this control?
- Where does focus go after this action?

## Common false positives

- Clickable `div` that wraps a real `button`/`a` handling the interaction.
- Decorative images correctly marked `alt=""`.
- Components from accessible UI libraries (Radix, Headless UI, React Aria, Angular CDK) that supply ARIA internally — check usage, not the library.

## Stack-specific considerations

- **React**: `htmlFor` vs `for`; fragments and focus management on route change in SPAs.
- **Next.js**: `next/image` requires `alt`; route announcer exists in the App Router.
- **Vue / Nuxt**: `v-html` content bypasses template semantics.
- **Angular**: CDK `a11y` module (`FocusTrap`, `LiveAnnouncer`).
- **Svelte**: compiler emits a11y warnings — check whether they are suppressed (`svelte-ignore a11y-*`).
- **React Native / mobile**: `accessibilityLabel`, `accessibilityRole`, touch target size (44×44 pt iOS, 48×48 dp Android).
