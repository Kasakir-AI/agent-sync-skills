---
name: qwik-development
description: Guides development of resumable Qwik apps and server-backed routes. Use when building components, debugging reactive state or serialization, implementing loaders and actions, or updating a Qwik deployment.
---

# Qwik Development

Match imports and examples to the installed major in the lockfile. Qwik 1 uses `@builder.io/qwik` and `@builder.io/qwik-city`. Qwik 2 uses `@qwik.dev/core` and `@qwik.dev/router`, with schema helpers in `@qwik.dev/utils`. Check the workspace's framework and adapter together before migrating. See [routing and upgrade notes](references/routing-and-upgrades.md).

## Components and state

- Use `component$` for resumable component boundaries and QRLs for lazy handlers. A `$` in your own function name alone does not create a QRL. When extracting a handler, use `$(() => ...)` or pass a closure to a supported `$` API.
- Keep captured state small and serializable. Use signals, supported store values, or small data objects. Keep secrets and server-only clients outside browser-reachable code. Values marked with `noSerialize()` become `undefined` after serialization, so recreate the handle in the browser where needed.
- Use `useSignal` for a single value and assign to `.value`. Replace an object or array held in a signal when it changes. Use `useStore` for reactive object fields, and read those fields through the proxy at the point you need them.
- Use the second event-handler argument for the listener's element. For lazy handlers, express cancellation with `preventdefault:submit` or `preventdefault:click` where appropriate. A delayed handler can run after the browser's default action.

```tsx
import { component$, useSignal } from "@qwik.dev/core";

export const Counter = component$(() => {
  const count = useSignal(0);

  return (
    <button type="button" onClick$={() => { count.value += 1; }}>
      Count: {count.value}
    </button>
  );
});
```

## Pick the right execution point

| Need | Use |
| --- | --- |
| Work caused by a click or input | A lazy event handler |
| Value derived from reactive state | `useComputed$` |
| Reactive side effect or setup before first render | `useTask$` with explicit `track` and cleanup where needed |
| Browser-only initialization such as mounting a DOM widget | `useVisibleTask$` when an event or other lazy hook cannot do it |
| Initial server data for a route | `routeLoader$` |
| Server mutation from a form | `routeAction$` with `Form` and server-side validation |

`useTask$` may first run on the server or browser, depending on where the component renders. An SSR task does not automatically run again when the page resumes. Register dependencies with `track()` before any browser guard or asynchronous work. Awaited tasks can block rendering. For a reactive request, cancel superseded work and handle failures before updating UI state.

## Routes and verification

- Use `src/routes/<segment>/index.tsx` for pages, `[id]` for dynamic segments, and `layout.tsx` for shared layout and middleware. Export route-bound loaders and actions from the matching route module, re-exporting shared definitions where required.
- Treat route params and form fields as untrusted. Validate their shape, check authorization on the server for every read or mutation, and return only data intended for the browser. Keep the adapter's request-origin protections enabled.
- Run the project's type check and production build. Test the deployed adapter or its production-equivalent preview with a direct page load, client navigation, first interaction, and both valid and invalid form submissions. For native form support, repeat with JavaScript disabled.
- When diagnosing resumability, inspect the initial HTML and network activity on first interaction. Prefetching and browser-only tasks can load code before the first click.
