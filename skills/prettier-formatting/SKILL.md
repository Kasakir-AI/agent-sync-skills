---
name: prettier-formatting
description: Configures Prettier and verifies consistent formatting across editors, hooks, and CI. Use when introducing Prettier, changing formatting rules, debugging conflicting fixes, or scoping a formatting pass.
---

# Prettier Formatting

## Use the project's formatter

1. Locate the package-manager lockfile, workspace root, format scripts, Prettier version, configuration files, and ignore rules. Check whether the affected paths use a nearer config or an explicit config in a script. Prettier searches upward from the input file and uses the first configuration it finds.
2. When adding Prettier, pin an exact local version and commit the lockfile alongside it. For npm, use `npm install --save-dev --save-exact prettier`, then run it through package scripts. Use the equivalent local workflow for the project's package manager.
3. Keep the config small. Use `overrides` for file-specific options. Preserve the repo's newline policy and check `.editorconfig` and `.gitattributes` before changing `endOfLine`.
4. Use built-in parsers where possible. For an additional language, check the plugin's compatibility with the pinned formatter and declare it explicitly in `plugins`. Review changes to executable config and plugins as code.

Example `.prettierrc.json` for a project that opts into single quotes and wraps Markdown prose:

```json
{
  "singleQuote": true,
  "overrides": [
    {
      "files": "*.md",
      "options": { "proseWrap": "always", "printWidth": 80 }
    }
  ]
}
```

Let Prettier infer the parser by filename. Only set a parser in a targeted override or for input without a recognizable path. For stdin, pass `--stdin-filepath` so config and parser resolution use the intended file.

## Scope and diagnose the run

```sh
# npm examples after installing the pinned local dependency
npm exec -- prettier --check .
npm exec -- prettier --write src/index.ts
npm exec -- prettier --check "src/**/*.{js,jsx,ts,tsx}"
npm exec -- prettier --find-config-path src/index.ts
npm exec -- prettier --file-info src/index.ts
```

- Use `--check` in CI with the locked dependency install. It exits 1 for formatting differences and 2 for formatter errors. Keep the CI working directory and scope consistent with the package scripts.
- Use `--write` only on the intended files. Keep a full-repository adoption pass separate from behavior changes. Review the resulting file list and diffs before expanding scope.
- Put generated output, vendored files, and package-manager-owned lockfiles in `.prettierignore` where needed. Lockfiles should be updated by their package manager. Prettier's CLI also reads `.gitignore` in the working directory by default. Explicit `--ignore-path` arguments replace the default list, so include each ignore file the command needs.
- For unexpected output, compare versions, the selected config and inferred parser, the running directory, and plugin resolution. `--file-info` reports whether Prettier considers a file ignored and which parser it infers. `--find-config-path` prints the config path.
- When the CLI and editor disagree, configure the editor to use the workspace version, verify its formatter selection for the file's language, and inspect any formatting or ESLint fixes that run on save.

## Coordinate ESLint and staged formatting

For ESLint flat config, install a compatible `eslint-config-prettier` and place its flat config after entries whose formatting rules it should disable. Use documented plugin names in ESLint so the rule IDs match. Run lint and format checks separately unless the repository intentionally uses Prettier as an ESLint rule. Use the legacy `extends` entry only for repositories still using legacy ESLint configuration.

```js
import prettier from "eslint-config-prettier/flat";

export default [
  // Existing lint config entries go here.
  prettier,
];
```

If a pre-commit hook is wanted, use the existing hook runner with lint-staged. Let lint-staged pass and stage the matched files. A JSON config entry such as `"*.{js,jsx,ts,tsx,json,css,md,yaml,yml}": "prettier --ignore-unknown --write"` limits writes to staged paths. Keep mutating commands that match the same files in a single sequential task list to avoid races. Keep CI checks even when hooks are installed.

- [CLI options](https://prettier.io/docs/cli/)
- [Configuration and overrides](https://prettier.io/docs/configuration)
- [ESLint flat config integration](https://github.com/prettier/eslint-config-prettier#installation)
