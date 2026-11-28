---
name: jest-testing
description: Writes and debugs Jest tests for JavaScript and TypeScript. Use when configuring test discovery and transforms, mocking dependencies, testing async or React behavior, or investigating failures and flakiness.
---

# Jest Testing

## Start with the project configuration

Read the package scripts, installed Jest version, config, and a nearby test. Use the repository's test command so the same transforms, setup files, and workspace project selection apply in local runs and CI.

- Identify the module format Jest actually executes. A TypeScript or JavaScript ESM source file can be transformed to CommonJS. Keep the transformer output, module resolution, and aliases consistent with the intended mode.
- Use the Node environment for server tests and `jest-environment-jsdom` for DOM tests. Install a compatible jsdom environment package if the project does not carry one. Load matchers such as `@testing-library/jest-dom` with `setupFilesAfterEnv`.
- Keep discovery predictable. Use `testMatch` glob patterns or `testRegex`, and verify the effective file list after changing either. Set `collectCoverageFrom` when unimported source files should count. Enforce agreed limits with `coverageThreshold`.
- Preserve the project's transform and type-check setup. If the transformer strips types without checking them, run the project's type-check separately.

## Test observable behavior

- Give each test one behavior to establish. Assert returned values, visible DOM changes, written records, or protocol effects. Assert mock calls when the interaction itself is part of the behavior, such as submitting a payload once.
- Isolate mutable state and resources per test. Use real collaborators when cheap and deterministic. Mock unstable process boundaries such as external APIs, and keep an integration test where the real boundary matters.
- Await or return asynchronous assertions. Use `await expect(work()).rejects.toThrow(...)` for failures. If using a callback-style test, use `done` and forward assertion failures to it. Choose one completion mechanism per test.
- In UI tests, select accessible elements by role and name where available, and use label text for inputs that lack a suitable role. Create a user with `userEvent.setup()` and await its interactions. Use `findBy*` for eventual presence, `queryBy*` for immediate absence, and `waitFor` for a retried assertion. Keep side effects outside `waitFor`.
- Use snapshots for small, stable outputs. Inspect each snapshot diff before updating it and run snapshot updates against the affected test files.

## Choose and clean up mocks

| Need | Jest API |
| --- | --- |
| Substitute a callback or dependency | `jest.fn()` with a local implementation |
| Temporarily wrap an existing method | `jest.spyOn()`, with an explicit override when the original must not run |
| Replace a CommonJS dependency | `jest.mock()` or a manual mock |
| Replace a native ESM dependency | Register with `jest.unstable_mockModule()`, then dynamically import the consumer |
| Clear call history and retain behavior | `jest.clearAllMocks()` |
| Clear call history and remove mock implementations | `jest.resetAllMocks()` |
| Restore spied methods and replaced properties | `jest.restoreAllMocks()` |

`restoreAllMocks()` covers spies and properties created with the corresponding Jest APIs. Recreate standalone mocks per test or explicitly clear or reset them. Use fake timers only where scheduling matters. Restore real timers in cleanup and use the asynchronous timer APIs when the callback path includes promises.

## Diagnose failures

Pass these options to the installed Jest binary via the project's test command.

| Symptom | First check |
| --- | --- |
| Test is missing | `--showConfig` and `--listTests` to inspect projects, roots, and discovery |
| A single test needs reproduction | `--runTestsByPath path/to/file.test.ts -t 'test name'` |
| Passes alone and fails with the suite | Run the containing project and inspect leaked globals, mocks, timers, and shared fixtures |
| Process does not exit | Use `--detectOpenHandles` for diagnosis and close the reported resources |
| Coverage unexpectedly changed | Inspect the collected file list, coverage provider, and exclusions |

See [configuration, module mocks, and UI examples](references/configuration-and-examples.md) and the [Jest configuration reference](https://jestjs.io/docs/configuration).
