---
name: eslint-config
description: "Configure ESLint for JavaScript and TypeScript, including typed linting, plugins, and custom rules. Use when setting up flat config, migrating legacy config, or debugging lint behavior and performance."
---

# ESLint configuration

- Inspect the lockfile, Node version, package module type, package scripts, editor config, and framework presets. Check peer dependency ranges together when upgrading ESLint, its parser, and plugins.
- Use flat config for current ESLint. ESLint 10 removed the legacy format and starts config lookup from each linted file's directory. In a monorepo, inspect the effective config for files in multiple packages. A nested config does not automatically inherit a parent config.
- Scope presets and overrides with `files`. Matching entries merge in order, so place deliberate overrides after presets. Declare globals for the relevant runtime through `languageOptions.globals`.
- Use `globalIgnores()` to exclude files or directories project-wide. Use an `ignores` key alongside `files` when only that config entry should skip a match. ESLint flat config does not read `.eslintignore`.
- Start with recommended rules. Enable type-aware rules where their findings justify the cost. With typescript-eslint's project service, scoped files must belong to their nearest TypeScript project. Add intended source files to the project or lint out-of-project files with an untyped preset. Keep any `allowDefaultProject` exceptions small.
- Keep plugin namespaces conventional so presets and conflict-disabling configs recognize them. If the repo uses Prettier, run its checks separately and put `eslint-config-prettier/flat` after configs that could enable conflicting rules.

## Flat config for JS and TS

This example targets a current ESLint with `defineConfig()` and assumes matched TypeScript files are included in a `tsconfig.json`. Install compatible versions of ESLint, `@eslint/js`, `typescript`, `typescript-eslint`, and `globals` in the project. Adjust the file scopes to the repository.

```js
// eslint.config.mjs
import js from "@eslint/js";
import { defineConfig, globalIgnores } from "eslint/config";
import globals from "globals";
import tseslint from "typescript-eslint";

export default defineConfig([
  globalIgnores(["**/dist/", "**/coverage/"]),
  js.configs.recommended,
  {
    files: ["src/**/*.{ts,mts,cts}"],
    extends: [tseslint.configs.recommendedTypeChecked],
    languageOptions: {
      parserOptions: { projectService: true },
    },
  },
  {
    files: ["scripts/**/*.{js,mjs,cjs}", "eslint.config.mjs"],
    languageOptions: { globals: globals.node },
  },
  {
    linterOptions: { reportUnusedDisableDirectives: "error" },
  },
]);
```

Use the TypeScript preset's equivalents for core rules it replaces, such as `@typescript-eslint/no-unused-vars`. Add framework and test globals only to matching files. For syntax-only TypeScript linting, use `tseslint.configs.recommended` and omit the project service.

## Diagnose and verify

Use the repo's scripts or its locally installed ESLint. Check a representative file from each relevant scope:

```sh
npx eslint --print-config src/index.ts
npx eslint --debug src/index.ts
npx eslint .
```

Use `--cache` for repeat runs. In CI, persist a cache only when its key accounts for dependencies and config. Type-aware results can depend on files other than the lint target, so use an uncached full run for an authoritative check. Pass explicit staged paths when integrating with a staged-file runner. `--no-error-on-unmatched-pattern` alone does not select files. Review changes after `--fix`.

See [migration and custom rules](references/migration-and-rules.md) for preserving config behavior and testing a local rule. [ESLint configuration](https://eslint.org/docs/latest/use/configure/configuration-files) · [Typed linting](https://typescript-eslint.io/linting/typed-linting/)
