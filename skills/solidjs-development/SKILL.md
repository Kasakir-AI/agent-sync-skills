---
name: solidjs-development
description: Build and debug SolidJS interfaces and SolidStart routes using fine-grained reactivity. Use when working with Solid signals, stores, JSX, routing, asynchronous data, or server rendering.
---

# SolidJS development

## Establish the runtime

- Check the lockfile for `solid-js`, `@solidjs/router`, and `@solidjs/start`. The primitives below follow Solid 1.x. For a Solid 2 project, check its migration notes before copying effect, store, or async code.
- For a new project, use the [create-solid scaffolder](https://docs.solidjs.com/quick-start) (`npm create solid@<version>` for npm, with the scaffolder version you checked rather than `@latest`). Select SolidStart when the app needs its server or file-based routing features. For an existing project, use the package manager and scripts in the repo.

## Keep reads reactive

- A component body sets up each mounted instance. Read a signal with its accessor inside JSX, a memo, or a tracking scope. A top-level read captures the current value. Pass accessors to helpers that need later reads.
- Leave reactive props on `props`, or use `splitProps` to forward subsets and `mergeProps` for defaults. A getter can preserve reactivity when constructing objects. A destructure or spread into a plain object captures values.
- Use an accessor for a cheap derived value and `createMemo` to share or cache a pure computation. Use `createEffect` for synchronization with external systems. Effect dependency tracking covers synchronous reads. Capture dependencies before awaiting, and cancel or ignore obsolete async work.
- Register `onCleanup` in the owning scope for subscriptions, timers, or observers. Register it synchronously, before returning from the effect or component. An effect's cleanup runs before it reruns and on disposal.
- Use signals for scalar or replaceable values, and `createStore` for property-level tracking on nested objects and arrays. Update through the store setter. For refreshed snapshots, consider `reconcile` with a stable item key to preserve identity.

```tsx
import { createMemo, createSignal } from "solid-js";

export function Counter(props: { step: number }) {
  const [count, setCount] = createSignal(0);
  const next = createMemo(() => count() + props.step);

  return (
    <button onClick={() => setCount(next())}>
      Count {count()}, next {next()}
    </button>
  );
}
```

## Choose control flow by identity

- Use `<For>` when state should follow item identity through insertions and reordering. It matches items by identity. A fresh object with the same ID can still remount the row. Its index is an accessor.
- Use `<Index>` when state should stay with a position. Its item is an accessor and its index is a number.
- Use `<Show>` for conditional subtrees and `<Switch>` with `<Match>` for ordered alternatives. With a render callback, non-keyed `Show` passes an accessor. Use `keyed` when changing the truthy value should recreate the subtree.
- Put shared dependencies in a typed context. Build request-specific state in the provider for each SSR request. For wrappers inspecting children repeatedly, use the `children` helper to resolve `props.children` once per reactive evaluation.

## Load and mutate data

- Use `createResource` for component-scoped fetching in Solid 1.x. Supply a reactive source and wrap the reading subtree in `Suspense` and `ErrorBoundary`. Treat an empty success, pending load, and failure as separate states.
- With a compatible Router or SolidStart version, use `query` and `createAsync` for route data. Preload with the same query and arguments that the component reads. Keep preloads free of mutations since intent-based preloading can run before navigation.
- Read route params inside the reactive source. Use Router `A` for internal links and mark root links `end` when they should match only the root path.
- Keep credentials and authorization in server functions or handlers. Authorize each read and mutation with request identity. Return only data intended for the client. Avoid browser globals during server rendering and keep the initial client render consistent with SSR output.

See [Data and routing patterns](references/data-and-routing.md) for resource fetches and route preloads.

## Verify the change

Run the repo's type checks, tests, and build. Exercise signal and prop updates after mount, list reordering, navigation between params on the same route, and loading and failure states. For SSR, also load the URL directly and check hydration.
