---
name: cypress-e2e
description: "Write and debug Cypress end-to-end tests for browser workflows. Use when testing user journeys, controlling network responses, setting up test sessions, or running Cypress in CI."
---

# Cypress end-to-end testing

- Read the installed Cypress version, config and support file, package scripts, and existing specs. Extend the repo's conventions for selectors, helpers, and test data.
- Keep test isolation enabled. Set up each test's data through a test-only API or a Node-side `cy.task()`. Give parallel workers separate data or unique IDs. Guard any reset or seed operation against shared and production environments.
- Exercise the real backend for critical journeys. Stub individual browser requests for deterministic empty, error, or boundary cases and for dependencies the test cannot control.
- Use stable `data-cy` hooks for controls whose labels may change. Use a label, role, or visible text when the wording or accessibility contract is what you are testing.

## Wait on the application

Register an intercept before the action that sends the request. Scope it by HTTP method and pathname. Use the alias when the request matters and assert the visible outcome with retryable queries.

```ts
it("shows an error and enables retry", () => {
  cy.intercept(
    { method: "GET", pathname: "/api/projects" },
    { statusCode: 503, body: { error: "Temporarily unavailable" } },
  ).as("getProjects");

  cy.visit("/projects");
  cy.wait("@getProjects").its("response.statusCode").should("eq", 503);
  cy.get('[data-cy="project-error"]').should("be.visible");
  cy.get('[data-cy="retry-projects"]').should("be.enabled");
});
```

- Use `.should()` for state that can change. Its callback can run repeatedly, so keep side effects and Cypress commands out of it. Use `.then()` for one-time work with a yielded value. Cypress commands are queued and cannot be awaited as promises.
- Query again after an action that can rerender the page. Keep the query and its assertion in the same retryable chain.
- Use `cy.request()` for direct HTTP setup. It bypasses `cy.intercept()`. For a missed browser intercept, check registration order, method, pathname, and whether a browser cache served the response.
- For fixtures, pass `{ fixture: "projects.json" }` as the intercept response. Keep fixtures free of sensitive data and representative of the API schema.
- Test responsive behavior at the app's actual breakpoints with `cy.viewport(width, height)` before visiting. Assert that the intended controls are usable.

## Authenticate and run

Use the real login UI in login specs. For other specs, cache a verified API login with `cy.session()`, then call `cy.visit()` outside the session setup in each test. See [sessions and CI](references/sessions-and-ci.md) for a cookie-based example and CI setup.

Use the project's installed Cypress binary or package script. With dependencies installed, `npx cypress run --spec cypress/e2e/projects.cy.ts` runs a single spec and `npx cypress open` opens the interactive runner. Start the app first. If a test flakes, rerun it on its own and inspect the failing command, network activity, and CI artifacts before tuning retries or timeouts.

[Cypress retry behavior](https://docs.cypress.io/app/core-concepts/retry-ability) · [Intercept API](https://docs.cypress.io/api/commands/intercept)
