# Network mocks, timers, and runner setup

## Network mocks with MSW 2

In the shared test setup for a Node-based runner, install baseline handlers with `setupServer` and use `server.use` for per-test responses. Import the lifecycle hooks from the runner if globals are disabled.

```ts
import { http, HttpResponse } from "msw";
import { setupServer } from "msw/node";

export const server = setupServer(
  http.get("/api/profile", () => HttpResponse.json({ name: "Sam" })),
);

beforeAll(() => server.listen({ onUnhandledRequest: "error" }));
afterEach(() => server.resetHandlers());
afterAll(() => server.close());
```

In a test, install an override before rendering.

```ts
server.use(http.get("/api/profile", () => new HttpResponse(null, { status: 503 })));
```

Use the same origin and URL resolution as the app. If Node's fetch implementation rejects relative URLs, set or inject an absolute API origin and match it in the handlers. For browser-run tests, use the browser worker integration. Avoid concurrent tests that override one shared server's handler state.

## Timers and matchers

- For a debounce test, install the fake clock first, create user-event with `advanceTimers: vi.advanceTimersByTime` or the Jest equivalent, await typing, and advance just beyond the debounce interval. Wrap explicit clock advancement in the adapter's update helper when it drives framework state.
- Flush intended pending timers before restoring real timers. Await any outstanding async assertions before teardown.
- For jest-dom use `import "@testing-library/jest-dom"` in Jest setup, or `import "@testing-library/jest-dom/vitest"` in Vitest setup. Configure a DOM test environment for tests using `screen`. If auto-cleanup does not register in your runner, call the adapter's `cleanup` from its per-test teardown hook.

- [Testing Library async methods](https://testing-library.com/docs/dom-testing-library/api-async/)
- [Testing Library fake timers](https://testing-library.com/docs/using-fake-timers/)
- [MSW HTTP handlers](https://mswjs.io/api/http)
