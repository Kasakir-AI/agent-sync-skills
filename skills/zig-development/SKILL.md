---
name: zig-development
description: Build, test, and migrate Zig systems code with explicit memory ownership and error handling. Use when editing Zig code, build scripts, package manifests, or C interop.
---

# Zig development

## Work against the project's Zig release

- Compare `zig version` with the toolchain pin in CI or development configuration and the minimum in `build.zig.zon`. The manifest minimum does not replace an exact toolchain pin. Match the language reference and standard library to the compiler, especially for build scripts, I/O, and reflection.
- For new projects, run `zig init` in the intended project directory using the chosen release. For existing projects, inspect `zig build --help`, `build.zig`, and CI for steps, target options, and package conventions.
- Declare modules and dependencies in the build graph. Set target and optimization consistently across artifacts and C dependencies. Include required source files in the manifest's package paths.

```sh
zig version
zig build --help
zig build
zig build test
zig fmt --check build.zig build.zig.zon src
```

Run the repo's test and formatting steps when it defines them. `zig build test` requires a test step. Use `zig test path/to/file.zig` for standalone tests that need no build-provided imports or link options.

See [Build, I/O, and C interop](references/toolchain.md) for a working build shape and release-specific migration points.

## Make ownership and errors explicit

- Pass an allocator to code that allocates. Document owned results, their cleanup, and borrowed results' lifetimes. Keep arenas scoped to a request, batch, or phase and copy any data that must outlive arena teardown. Use a fixed buffer when bounded capacity and explicit out-of-memory behavior fit the contract.
- Register `defer` after acquiring temporary resources and `errdefer` after acquisitions whose ownership transfers on success. Release memory with the allocator that provided it, or through the matching foreign-library release function.
- Prefer slices for bounded data and optionals for meaningful absence. Validate lengths at trust and C boundaries before slicing or allocating. Preserve sentinel guarantees for C strings and reject embedded NULs when they would alter a filename or argument.
- Propagate errors with `try`. Use an explicit error set when callers depend on a stable set of failures. Handle recoverable cases deliberately and reserve panics for violated invariants. Treat uninitialized storage as unreadable on every build mode.
- Use `comptime` parameters for types and compile-time configuration, and `inline for` when the body needs compile-time values per iteration. Check reflection APIs against the pinned Zig version. Keep runtime input handling in runtime code.

```zig
const std = @import("std");

// Caller owns the returned slice and frees it with allocator.
fn terminatedLine(allocator: std.mem.Allocator, input: []const u8) ![]u8 {
    var bytes: std.ArrayList(u8) = .empty;
    defer bytes.deinit(allocator);

    try bytes.appendSlice(allocator, input);
    try bytes.append(allocator, '\n');
    return bytes.toOwnedSlice(allocator);
}

test "terminated line contains one appended newline" {
    const allocator = std.testing.allocator;
    const line = try terminatedLine(allocator, "ready");
    defer allocator.free(line);

    try std.testing.expectEqualStrings("ready\n", line);
}
```

The example uses the allocator-parameter form of `std.ArrayList` from Zig 0.15 and later. Growth can invalidate pointers or slices into the list.

## Verify ownership and target behavior

Test malformed input, error cleanup, and boundary sizes with `std.testing.allocator`. Exercise allocation failure when cleanup is part of the change. Use the build graph to compile and link the deployment targets, and run tests on the target or an appropriate runner when behavior depends on its ABI or OS.
