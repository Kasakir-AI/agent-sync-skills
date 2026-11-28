---
name: express-api
description: "Build and maintain HTTP APIs with Express, including routing, validation, and error handling. Use when adding endpoints or middleware, securing an API, or migrating an existing Express app."
---

# Express HTTP APIs

- Check the installed Express and Node versions, the API contract, and middleware order. Keep app construction separate from listening so requests can be tested without starting the production server. Use routers for domain boundaries and extract shared business logic as it grows.
- Validate route params, queries, and bodies with schemas that model the public contract. Pass the parsed values downstream so defaults, coercion, and field allowlists actually take effect. In Express 5, `req.query` is a getter. Store any shared parsed input in `res.locals` or pass it directly to a service.
- Validate authentication before protected operations. Check authorization for the specific action and resource, including tenant ownership. Set privileged fields server-side and use parameterized data access.
- Preserve existing response envelopes, status codes, and authentication behavior when modifying routes. Use `201` for created resources and end `204` responses without a body. Install an unmatched-route handler after routers and the error handler last.
- Express 5 forwards rejections from returned promises. Await work inside async handlers so rejections propagate. On Express 4, use the project's rejection-forwarding wrapper or explicitly catch rejections and call `next(err)`. Both versions need an explicit error handoff from detached callbacks.
- Use bounded parsers for the content types you accept. Mount any routes that verify signed raw bodies ahead of a general parser or parse those routes independently. Map expected parser failures to client errors and keep stack traces and raw request data out of responses.

## Express 5 route with Zod 4

The injected `users` service creates an unprivileged user from an email and returns an ID and email. This example models public registration. Add the appropriate authorization middleware for a protected administrative endpoint.

```js
// app.mjs
import express from "express";
import { z } from "zod";

const registration = z.strictObject({ email: z.email() });
const parserErrors = new Map([
  ["entity.parse.failed", [400, "invalid_json"]],
  ["entity.too.large", [413, "body_too_large"]],
  ["charset.unsupported", [415, "unsupported_charset"]],
  ["encoding.unsupported", [415, "unsupported_encoding"]],
]);

export function createApp({ users, reportUnexpectedError }) {
  const app = express();
  app.disable("x-powered-by");

  app.post("/users", express.json({ limit: "16kb" }), async (req, res) => {
    const result = registration.safeParse(req.body);
    if (!result.success) {
      res.status(400).json({ error: "invalid_registration" });
      return;
    }

    const { id, email } = await users.register(result.data);
    res.status(201).json({ data: { id, email } });
  });

  app.use((_req, res) => {
    res.status(404).json({ error: "not_found" });
  });

  app.use((err, req, res, next) => {
    if (res.headersSent) return next(err);

    const parserError = parserErrors.get(err?.type);
    if (parserError) {
      const [status, error] = parserError;
      return res.status(status).json({ error });
    }

    reportUnexpectedError(err, req); // Inject a redacting, non-throwing logger.
    return res.status(500).json({ error: "internal_error" });
  });

  return app;
}
```

Map expected service outcomes to the API's public errors. For registration, consider the existing account-disclosure policy before returning a distinguishable duplicate-account response.

## Deploy and verify

Use TLS and secure headers, scoped CORS and rate limits, the deployment's verified proxy configuration, and a bounded shutdown path. Test at the HTTP boundary for success, malformed and oversized payloads, unauthorized access where applicable, and rejected async work. See [deployment and HTTP tests](references/deployment-and-tests.md).

[Express 5 migration guide](https://expressjs.com/en/guide/migrating-5/) · [Express error handling](https://expressjs.com/en/guide/error-handling.html) · [Zod 4 migration guide](https://zod.dev/v4/changelog)
