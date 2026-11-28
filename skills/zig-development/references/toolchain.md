# Build, I/O, and C interop

## Build graph for Zig 0.17

This example expects `src/main.zig` and colocated tests. Wire the package's other test roots explicitly when applicable.

```zig
const std = @import("std");

pub fn build(b: *std.Build) void {
    const app = b.createModule(.{
        .root_source_file = b.path("src/main.zig"),
        .target = b.standardTargetOptions(.{}),
        .optimize = b.standardOptimizeOption(.{}),
    });
    const exe = b.addExecutable(.{ .name = "example", .root_module = app });
    b.installArtifact(exe);

    const run = b.addRunArtifact(exe);
    run.addPassthruArgs();
    b.step("run", "Run the executable").dependOn(&run.step);

    const tests = b.addTest(.{ .root_module = app });
    const run_tests = b.addRunArtifact(tests);
    b.step("test", "Run unit tests").dependOn(&run_tests.step);
}
```

- In 0.17 use `run.addPassthruArgs()` for `zig build run -- ARG`. In 0.16, the run step reads `b.args` and passes them to `addArgs`.
- For libraries on the module-based build API, use `b.addLibrary` with `.root_module` and select linkage as needed. Link dependencies and configure include paths on the owning module. Importing a Zig module and linking a C artifact are separate build operations.
- Prefer build steps and tracked paths for generated inputs. If porting a build script that probes files during configuration, check the pinned release's build cache dependency APIs.

## I/O

Zig 0.16 and later pass an explicit `std.Io` instance to standard-library I/O operations. Obtain it at the application boundary and pass it to the functions that need it.

```zig
const std = @import("std");

pub fn main(init: std.process.Init) !void {
    try std.Io.File.stdout().writeStreamingAll(init.io, "ready\n");
}
```

For file and network code, use the matching release's `std.Io` APIs for open, read, write, and close. Bound reads of external data. For buffered writers, flush and handle errors before closing the underlying resource.

## C boundaries

- On Zig 0.16 and later, replace `@cImport` with a translated module. Put includes and preprocessor definitions in a wrapper header. Use the translate-c package or the build API supported by the pinned release, then add the generated module as an import. Keep its target, definitions, and include paths aligned with the C build.
- Link the matching library and libc when required. Check the build's pkg-config and sysroot behavior when cross-compiling so the target build uses target headers and libraries.
- Use C-compatible layouts and types at ABI boundaries. Validate pointer and length pairs before converting to slices. Keep foreign memory, error codes, and callback lifetimes explicit.

- [Zig downloads and release-specific documentation](https://ziglang.org/download/)
- [Zig 0.16 I/O and C translation changes](https://ziglang.org/download/0.16.0/release-notes.html)
- [Zig 0.17 build system changes](https://ziglang.org/devlog/2026/)
