---
name: go-development
description: Develops and reviews Go packages, commands, and services. Use when changing Go modules, public APIs, error handling, concurrency, or tests.
---

# Go Development

## Match the module and its callers

- Read `go.mod`, any `go.work`, build tags, and the CI toolchain. The module's `go` directive sets the language version. Check the minimum toolchain that users build with before adopting new library APIs.
- Follow the existing package boundaries. Start a new module with the intended import path. Put private packages under `internal/`, group multiple commands under `cmd/` when useful, and keep entry points focused on wiring and process lifecycle.
- Define a narrow interface where a caller needs substitution. Constructors can return concrete types so additional methods remain usable without changing an interface. Preserve exported behavior, useful zero values, and error identities that callers depend on.
- Update a targeted dependency with `go get module@version`, then run `go mod tidy` when the import graph changed. Review both `go.mod` and `go.sum`. Use the project's pinned tool mechanism. A module supporting the `tool` directive can add a tool with `go get -tool package@version` and run it with `go tool name`.
- In multi-module repos, verify each affected module. If users build modules independently, test with `GOWORK=off` to expose dependencies supplied only by local workspace replacements.

## Keep errors and resource ownership explicit

- Return errors for expected failures. Add operation context at a useful boundary, without credentials or sensitive input. Wrap with `%w` if callers should be able to inspect the cause with `errors.Is` or `errors.As`. Translate internal errors at package or protocol boundaries where their identity is intentionally private.
- Acquire before deferring cleanup. Handle close, flush, and commit errors when they can affect success. In a loop, scope each acquisition to a function or release it before advancing.
- Pass `context.Context` first in request-scoped APIs. Derive timeouts from the parent and call the cancel function. Pass the context into the operation itself, such as `http.NewRequestWithContext` or `QueryContext`.
- Stop using a resource before closing it. Establish which layer owns bodies, files, channels, and transaction cleanup. For HTTP clients, close the response body on each successful `Do` call and handle non-success status codes explicitly.

## Bound concurrent work

- Prefer a synchronous call until there is a concurrency requirement. Use a mutex for shared mutable state and channels for transfer or coordination. Keep protected state private and avoid copying values that contain a used mutex.
- For every goroutine, identify who starts it, what stops it, and who waits for it. For related tasks, use a cancellation-aware group with a concurrency limit or a finite worker pool. Pass the context to blocking I/O and make channel sends and receives cancellable when the peer can exit early.
- Close a channel from the sending side once all senders finish. Decide how callers observe partial results or errors before adding concurrent work.
- For modules with pre-Go 1.22 loop semantics, capture each iteration value before starting a goroutine or a parallel subtest. A range using assignment to predeclared variables still reuses those variables under newer semantics.

## Verify the change

```sh
go test ./...
go vet ./...
go test -race ./...
```

Format touched Go files with `gofmt`. Run the repository's build, lint, and vulnerability checks where configured, such as `govulncheck ./...`. Run the race detector on a supported target and exercise the concurrent path. It detects races only on paths executed by the test.

Use table-driven subtests for shared input/output cases, `t.Cleanup` for per-test resources, `t.TempDir` for files, and `httptest` for HTTP boundaries. Keep global environment changes and other process-wide mutations out of parallel tests. Test cancellation, error identity, and important cleanup when changing those behaviors.

See [concurrency and test patterns](references/concurrency-and-tests.md) and the [Go modules reference](https://go.dev/ref/mod).
