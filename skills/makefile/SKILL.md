---
name: makefile
description: Write and debug GNU Make build rules, dependency graphs, and recipes. Use when editing Makefiles or fixing stale outputs, tool overrides, or parallel build failures.
---

# GNU Make

## Model the build graph

- Check which make implementation and minimum version the project supports. Pattern rules of the form `%.o: %.c`, order-only prerequisites, and `.PHONY` in these examples assume GNU Make.
- Give each generated file a rule with its actual inputs. List generated headers and tools as prerequisites when they affect output. A compiler-generated dependency file cannot order first-build generation of a missing header.
- Use order-only prerequisites after `|` for output directories. Creating or removing another file changes the directory timestamp and should leave unrelated outputs current.
- Use `.PHONY` for command targets such as `all`, `test`, and `clean`. A phony prerequisite of a real target forces that target to rebuild.
- Set `.DEFAULT_GOAL` explicitly when including other makefiles or dependency files. Enable `.DELETE_ON_ERROR` for file-generating recipes so failed writes do not leave a target looking current.
- Give a single recipe ownership of each generated output. For one invocation producing multiple outputs, use grouped targets (`&:`) if the supported GNU Make version has them. For subprojects with independent graphs, use `$(MAKE) -C subdir` to propagate options and jobserver coordination.

## Write recipes and variables

- Start recipe lines with a literal tab unless the file sets a custom `.RECIPEPREFIX`. Each logical recipe line normally gets a fresh shell. Put dependent operations on one logical line with `&&`, such as `cd build && ./configure`. Use syntax supported by the recipe shell, which normally defaults to `/bin/sh` on Unix.
- Use `:=` for values computed once, `=` when expansion needs later values, and `?=` only for an undefined variable. GNU Make already defines `CC` by default, so `CC ?= gcc` usually retains `cc`. Accept ordinary command-line overrides such as `make CC=clang`.
- Use `$@` for the target, `$<` for the first prerequisite, `$^` for distinct prerequisites, and `$+` if link order and repeated prerequisites matter. Use `$$name` for a shell variable inside a recipe.
- Honor `CPPFLAGS`, `CFLAGS`, `LDFLAGS`, and `LDLIBS` in their respective positions. Keep build configurations in separate output directories or explicitly track flag changes when reusing outputs. Make normally compares files and timestamps, so changed command-line flags alone do not trigger a rebuild.
- Prefer explicit source lists for curated builds. Use `$(wildcard src/*.c)` when adding any matching file should include it automatically. Clean only named build outputs, and propagate removal failures.

## C example with GCC or Clang

```makefile
.DEFAULT_GOAL := all
.DELETE_ON_ERROR:
.PHONY: all clean

sources := src/main.c src/io.c
objects := $(patsubst src/%.c,build/%.o,$(sources))

all: build/app

build/app: $(objects)
	$(CC) $(LDFLAGS) -o "$@" $^ $(LDLIBS)

build/%.o: src/%.c | build
	$(CC) $(CPPFLAGS) $(CFLAGS) -MMD -MP -MF "$(@:.o=.d)" -MQ "$@" -c "$<" -o "$@"

build:
	mkdir -p "$@"

-include $(objects:.o=.d)

clean:
	rm -f build/app $(objects) $(objects:.o=.d)
```

`-MMD` records user headers and `-MP` emits empty header rules to tolerate renamed or removed headers. Keep the object and dependency files together. If a dependency file goes missing, rebuild its object to regenerate it.

## Diagnose behavior

- Use `make -n target` to inspect recipes in trusted projects. Make can still run parse-time shell functions, recipes that update included makefiles, and recipe lines containing `$(MAKE)` or marked with `+`.
- Use `make --trace target` where supported to see why targets rebuild, or `make -d target` for detailed rule search. Use `make -q target` for a real output. Exit status 0 means current, 1 means a rebuild is needed, and 2 means an error.
- Verify a clean parallel build with an explicit bound such as `make -j4`. Run Make again and check that file targets stay current, then change an input and check the expected targets rebuild. Invoke clean and build separately since `make -j4 clean all` permits them to overlap.

[GNU Make manual](https://www.gnu.org/software/make/manual/)
