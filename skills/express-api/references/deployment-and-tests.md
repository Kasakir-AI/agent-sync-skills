# Deployment and HTTP tests

## Configure middleware for the deployment

- Validate required settings once at startup. Keep secrets in the deployment environment or its secret store and omit their values from config errors. Apply secure headers with Helmet or the deployment's equivalent. Review the headers against browser clients and any assets the API serves.
- Leave `trust proxy` disabled when clients connect directly. Behind a proxy, trust only the actual proxy addresses or known path topology. Ensure the edge rewrites forwarded headers and the app cannot be reached over a shorter, untrusted path. Test client IP and protocol through the deployed proxy.
- Enable CORS only where browser clients need cross-origin access. Allowlist origins explicitly for credentialed requests. CORS governs browser access to responses. Enforce authorization server-side and address CSRF separately when using cookie authentication.
- Rate-limit at the boundary appropriate to the risk. Login and registration may need tighter limits than general requests. If requests are spread across instances, use a shared store or enforce limits at the gateway. Verify the key uses the intended client identity.
- Generate or validate request IDs and redact authorization headers, cookies, request bodies, and secret-bearing error fields from logs. Keep expected client errors separate from unexpected failures in operational logs.
- On shutdown, mark readiness unavailable, stop accepting requests with `server.close()`, and give in-flight work a bounded drain period before closing resources. Account for streaming or upgraded connections and the platform's termination deadline.

## Exercise the HTTP contract

With the example in `app.mjs`, install Supertest as a dev dependency and run `node --test app.test.mjs`:

```js
// app.test.mjs
import assert from "node:assert/strict";
import { test } from "node:test";
import request from "supertest";
import { createApp } from "./app.mjs";

test("rejects privileged fields before calling the service", async () => {
  let called = false;
  const app = createApp({
    users: { async register() { called = true; } },
    reportUnexpectedError() {},
  });

  await request(app)
    .post("/users")
    .send({ email: "test@example.com", role: "admin" })
    .expect(400, { error: "invalid_registration" });

  assert.equal(called, false);
});

test("returns a generic error when registration rejects", async () => {
  const app = createApp({
    users: { async register() { throw new Error("Internal failure details"); } },
    reportUnexpectedError() {},
  });

  await request(app)
    .post("/users")
    .send({ email: "test@example.com" })
    .expect(500, { error: "internal_error" });
});
```

Add cases for successful writes, malformed JSON, body limits, and authorization boundaries. For Express 5 migrations, also test optional and wildcard paths, query handling, static or dotfile routes, and parser errors against the existing contract.

[Express behind proxies](https://expressjs.com/en/guide/behind-proxies/) · [Body parser errors](https://expressjs.com/en/resources/middleware/body-parser/) · [Health checks and shutdown](https://expressjs.com/en/advanced/healthcheck-graceful-shutdown.html)
