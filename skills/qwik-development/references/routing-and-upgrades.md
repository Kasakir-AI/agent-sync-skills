# Qwik routing and upgrades

## Route form pattern

This Qwik 1 example validates a simple form on the server and reports validation failures in the page. For a mutation, scope data access to the authorized actor and return only the public result.

```tsx
// src/routes/greet/index.tsx
import { component$ } from "@builder.io/qwik";
import { Form, routeAction$, z, zod$ } from "@builder.io/qwik-city";

export const useGreet = routeAction$(
  ({ name }) => ({ greeting: `Hello, ${name}!` }),
  zod$({ name: z.string().trim().min(1).max(80) }),
);

export default component$(() => {
  const action = useGreet();

  return (
    <Form action={action}>
      <label for="name">Name</label>
      <input id="name" name="name" required maxLength={80} />
      {action.value?.failed && <p role="alert">Enter a valid name.</p>}
      {action.value && !action.value.failed && "greeting" in action.value && (
        <p role="status">{action.value.greeting}</p>
      )}
      <button type="submit" disabled={action.isRunning}>Greet</button>
    </Form>
  );
});
```

Use an endpoint or a server function for programmatic requests when the interaction does not fit a route form. For loader failures, select the correct status or redirect from the request event. Preserve distinct handling for missing records, forbidden access, and upstream failures.

## Moving between major versions

- Follow the upgrade guide for the target release. Review Node and Vite requirements, optimizer and router packages, JSX settings, adapter entry points, and output from the package migration. Update the lockfile and check that only one Qwik runtime is resolved.
- In Qwik 2, check the installed `ActionStore` type before porting error handling. Its router API exposes validation errors via `.error`. Check the installed docs before reusing a Qwik 1 `.value.failed` branch.
- For async state, review uses of `useResource$` against the target API. The Qwik 2 guide covers migration to async `useComputed$` and pending UI.
- Verify SSR and client navigation against the real adapter. Exercise loaders, native and enhanced form submissions, error display, session cookies, and first interaction on server-rendered HTML.

- [Qwik 1 loader docs](https://qwik.dev/docs/route-loader/)
- [Qwik 1 action docs](https://qwik.dev/docs/action/)
- [Qwik 2 upgrade guide](https://next.qwik.dev/docs/upgrade/)
- [Qwik 2 router API](https://next.qwik.dev/api/qwik-router/)
