# Jest Configuration and Examples

## Discovery and coverage

This is a fragment for a JavaScript/TypeScript project. Keep the repository's existing TypeScript and JSX transform. The `mjs` config itself does not require a TypeScript config loader.

```js
// jest.config.mjs
export default {
  testEnvironment: "node",
  testMatch: [
    "<rootDir>/src/**/*.test.[jt]s",
    "<rootDir>/src/**/*.test.[jt]sx",
  ],
  collectCoverageFrom: ["src/**/*.{js,jsx,ts,tsx}", "!src/**/*.d.ts"],
  coverageThreshold: {
    global: { branches: 80, functions: 80, lines: 80, statements: 80 },
  },
};
```

For mixed suites, use `/** @jest-environment jsdom */` at the top of DOM test files or configure separate Jest projects. Where TypeScript config files are already in use, check the configured loader supported by the installed Jest release.

## Mock native ESM before importing consumers

```js
import { expect, jest, test } from "@jest/globals";

const sendReceipt = jest.fn();
jest.unstable_mockModule("./mail.js", () => ({ sendReceipt }));
const { completeOrder } = await import("./complete-order.js");

test("sends the receipt for the completed order", async () => {
  sendReceipt.mockReset().mockResolvedValue(undefined);

  await completeOrder({ id: "order-1" });

  expect(sendReceipt).toHaveBeenCalledTimes(1);
  expect(sendReceipt).toHaveBeenCalledWith("order-1");
});
```

Use this pattern in a suite configured for native ESM. The mock API remains experimental. Verify ESM setup and any Node flags against the project's versions. A static import of the consumer runs too early for this mock.

## Test accessible React behavior

Assumes the jsdom environment, jest-dom matchers, and a component with a labeled email field plus an asynchronous success message.

```jsx
test("subscribes with the entered email address", async () => {
  const user = userEvent.setup();
  const subscribe = jest.fn().mockResolvedValue(undefined);
  render(<SubscribeForm onSubscribe={subscribe} />);

  await user.type(screen.getByRole("textbox", { name: /email/i }), "reader@example.test");
  await user.click(screen.getByRole("button", { name: /subscribe/i }));

  expect(await screen.findByText(/subscription confirmed/i)).toBeInTheDocument();
  expect(subscribe).toHaveBeenCalledWith("reader@example.test");
});
```

If the UI test needs fake timers, initialize with `userEvent.setup({ advanceTimers: jest.advanceTimersByTime })` after enabling them. On cleanup, run pending timers when needed for the component or library's teardown, then restore real timers even if cleanup fails. For async scheduling, use modern fake timers and await `jest.advanceTimersByTimeAsync(ms)` where supported.

See [Jest's ESM guide](https://jestjs.io/docs/ecmascript-modules) and [Testing Library's timer options](https://testing-library.com/docs/user-event/options/#advancetimers).
