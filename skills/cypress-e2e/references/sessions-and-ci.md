# Sessions and CI

## Cookie-based API login

This example assumes the test app sets an auth cookie from `POST /api/login` and returns the signed-in identity from `GET /api/me`. Configure `e2e.baseUrl` so relative request and visit URLs target the test app.

```ts
beforeEach(() => {
  cy.session(
    ["api-cookie", "project-editor"],
    () => {
      cy.env(["editorEmail", "editorPassword"]).then(({ editorEmail, editorPassword }) => {
        cy.request({
          method: "POST",
          url: "/api/login",
          body: { email: editorEmail, password: editorPassword },
          log: false,
        }).then(({ status }) => {
          expect(status, "login status").to.eq(200);
        });
      });
    },
    {
      validate() {
        cy.request({ url: "/api/me", log: false }).then(({ status, body }) => {
          expect(status, "session status").to.eq(200);
          expect(body.role, "session role").to.eq("editor");
        });
      },
    },
  );

  cy.visit("/projects");
});
```

Use a distinct session key for each account and auth method. Keep credentials out of the key, command output, fixtures, and artifacts. Supply disposable accounts through CI secrets. On installs without `cy.env()`, keep secrets in Node-side setup and upgrade before using this example. For apps that store a token in local storage, set it on the app's origin through `cy.visit(url, { onBeforeLoad(win) { ... } })` during session setup. A bare `window` can refer to the runner. Test cross-origin flows with `cy.origin()` where required and keep test accounts and artifacts scoped to the test environment.

## CI checklist

1. Install from the lockfile and use a runner that satisfies the project's Cypress and browser requirements. Match the developer and CI browser when reproducing a failure.
2. Build and start the app with its test config. Wait for a readiness endpoint before running the suite. For example, configure the Cypress GitHub Action's `start` and `wait-on` inputs when using that integration.
3. Run `npx cypress run` after installing the locked dependencies. Pass `--browser chrome` only when Chrome is installed. Run mode is headless by default.
4. Set retry or artifact policy in configuration. Preserve screenshots and server logs on failure. If recording video, enable it explicitly and restrict artifact visibility and retention. Verify that a failed spec fails the CI job.

[Sessions](https://docs.cypress.io/api/commands/session) · [Environment variables and secrets](https://docs.cypress.io/app/guides/environment-variables) · [CI setup](https://docs.cypress.io/app/continuous-integration/overview)
