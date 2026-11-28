# Data and routing patterns

## Component resource in Solid 1.x

```tsx
import { createResource, ErrorBoundary, Show, Suspense } from "solid-js";

declare function parseUser(value: unknown): { name: string };

async function fetchUser(id: string) {
  const response = await fetch(`/api/users/${encodeURIComponent(id)}`);
  if (response.status === 404) return null;
  if (!response.ok) throw new Error(`Request failed (${response.status})`);
  return parseUser(await response.json());
}

export function Profile(props: { id: string }) {
  const [user, { refetch }] = createResource(() => props.id || false, fetchUser);
  return (
    <ErrorBoundary fallback={(_, reset) => (
      <button onClick={() => { void refetch(); reset(); }}>Retry profile</button>
    )}>
      <Suspense fallback={<p role="status">Loading profile…</p>}>
        <Show when={user()} fallback={<p>Profile unavailable.</p>}>
          {(profile) => <h1>{profile().name}</h1>}
        </Show>
      </Suspense>
    </ErrorBoundary>
  );
}
```

Replace the declared parser with the project's response decoder. The relative fetch is for browser execution. On the server, use a server-side data function or a request-aware client. The resource handles which result to display when the source changes. If obsolete requests must also stop consuming network resources, wire an abort signal into the fetcher and manage its lifetime.

## File-based route in SolidStart

```tsx
import { Show } from "solid-js";
import { createAsync, query, useParams, type RouteDefinition } from "@solidjs/router";
import { readVisibleItem } from "~/server/items";

const getItem = query(async (id: string) => {
  "use server";
  return readVisibleItem(id);
}, "item-by-id");

export const route = {
  preload: ({ params }) => getItem(params.id),
} satisfies RouteDefinition;

export default function ItemRoute() {
  const params = useParams();
  const item = createAsync(() => getItem(params.id));
  return <Show when={item()}>{(value) => <h1>{value().title}</h1>}</Show>;
}
```

Implement `readVisibleItem` using the current request's auth context and validate the ID. Use the app's layout or route boundaries for pending and error UI. In a plain Router app, assign the preload to the route declaration instead of exporting file-based route metadata.

Use Router `action` for form mutations and keep writes in server-only code. Validate input and authorization on each submission. After writes, verify that matching queries revalidate and that redirect responses or explicit revalidation target the intended keys.

- [Router preload](https://docs.solidjs.com/solid-router/data-fetching/how-to/preload-data)
- [SolidStart data fetching](https://docs.solidjs.com/solid-start/v2/building-your-application/data-fetching)
