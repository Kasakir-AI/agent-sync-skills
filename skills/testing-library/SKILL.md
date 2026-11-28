---
name: testing-library
description: Test web interfaces with Testing Library queries, user interactions, and async assertions. Use when writing or debugging React, Vue, or DOM tests for accessible controls, forms, dialogs, or asynchronous UI updates.
---

# Testing Library

## Choose queries by what the user can identify

- Start with `getByRole(role, { name })` for named controls, headings, and landmarks. The name means the computed accessible name. Use role filters such as `checked`, `selected`, or heading `level` when they describe the behavior being tested.
- Use `getByLabelText` for labeled controls without a useful role, including password inputs. Use `getByText` for prose and `getByAltText` when the image's alternative text is the contract. A placeholder is a weak fallback for a field with no label. Use stable test IDs for elements whose identity has no useful semantic handle.
- Scope repeated controls with `within` on a dialog, row, or named region. Use `screen` for document-level queries, including portals attached to the body. For content rendered outside the document body, query its actual root.
- If a query for an interactive element fails, inspect the rendered roles and labels before switching selectors. Role queries exercise semantics that Testing Library can compute. Check keyboard behavior and focus separately, and use browser testing when real layout or browser APIs matter.

| Intent | Query or assertion |
| --- | --- |
| Present now | `getBy*` |
| May appear after an async update | `await findBy*` |
| Absent now | `expect(queryBy*()).not.toBeInTheDocument()` |
| A mounted node should be removed | `await waitForElementToBeRemoved(node)` |
| An existing node should change | `await waitFor(() => expect(node).toHaveTextContent(...))` |

Use plural queries when multiple matches are part of the contract. `queryBy*` still throws if it matches more than one element. For disappearance, start the removal wait while the node still exists. Use a retrying assertion for visibility changes on elements that stay mounted.

## Drive interactions and wait for outcomes

Use the repo's framework adapter and runner. Give each test its own `userEvent.setup()` instance and await its interactions. Use `fireEvent` for a low-level event that user-event cannot express or when testing that event directly. Keep repeated assertions side-effect free because `waitFor` retries when its callback throws.

```tsx
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { SettingsPage } from "./SettingsPage";

it("opens a dialog and saves changes", async () => {
  const user = userEvent.setup();
  render(<SettingsPage />);

  await user.click(screen.getByRole("button", { name: "Edit settings" }));
  const dialog = screen.getByRole("dialog", { name: "Edit settings" });
  await user.click(within(dialog).getByRole("checkbox", { name: "Email updates" }));
  await user.click(within(dialog).getByRole("button", { name: "Save" }));

  expect(await screen.findByText("Settings saved")).toBeVisible();
  await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
});
```

If using jest-dom matchers, register the entry point for the test runner in setup. Let the framework adapter handle normal update wrapping. Investigate unexpected React `act` warnings for unawaited interactions, unresolved state updates, or clock advancement outside the adapter.

## Control the test environment

- Mock HTTP at the network boundary when testing loading, errors, or successful responses. Reset per-test overrides. For a loading test, hold the response until the pending state has been observed.
- Create fresh provider state per render, such as router history, store instances, or a query client. Disable query retries in tests that assert an error unless retry behavior is under test.
- Use real timers by default. For fake timers, pass the runner's clock advancement function to `userEvent.setup({ advanceTimers })`, drive application timers explicitly, and restore the real clock after cleanup.
- Run the focused tests with the repo's runner. Use automated accessibility scans as a supplement to checking labels, focus order, keyboard interactions, and behavior in a real browser.

See [Network mocks, timers, and runner setup](references/test-environment.md) for setup examples and test isolation.
