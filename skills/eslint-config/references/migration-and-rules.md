# Migration and custom rules

## Migrate an existing config

1. Capture the resolved legacy config and lint results for source, tests, scripts, generated files, and nested packages. Use the project's installed ESLint for this baseline.
2. Convert the config to flat config. The [configuration migrator](https://eslint.org/docs/latest/use/configure/migration-guide) can generate a starting point from a legacy config. For JavaScript configs, it works from evaluated settings, so port dynamic logic manually.
3. Use native flat presets when available. Use `FlatCompat` from `@eslint/eslintrc` for a legacy shareable config and `fixupPluginRules()` or `fixupConfigRules()` from `@eslint/compat` for outdated rule APIs when an upgrade is unavailable. Check support for the target ESLint version and remove adapters once replacements are available.
4. Move environments and `/* eslint-env */` comments into scoped globals. Translate ignore patterns with their intended scope. For example, a legacy ignore of `temp.js` at any depth becomes `**/temp.js` in flat config. Add explicit dotfile ignores only where intended.
5. Compare `--print-config` and lint results with the baseline. Verify package-level lookup, editor behavior, and the full CI lint command before removing the legacy config.

## Add a local rule

Prefer existing rules or syntax restrictions where they cover the policy. For example, scope core `no-console` to service files to enforce a logging policy. Use a custom rule when it needs project-specific behavior. Define its message IDs and option schema, use `context.sourceCode` for scope information, and test valid, invalid, and shadowed cases. Add a fixer only when it preserves behavior.

This example forbids direct calls to the global `Date.now` method in code that should use an injected clock.

```js
// eslint-rules/use-clock.mjs
export default {
  meta: {
    type: "problem",
    schema: [],
    messages: { useClock: "Read the current time from the injected clock." },
  },
  create(context) {
    return {
      CallExpression(node) {
        const { callee } = node;
        if (
          callee.type === "MemberExpression" &&
          callee.object.type === "Identifier" &&
          callee.object.name === "Date" &&
          context.sourceCode.isGlobalReference(callee.object) &&
          (callee.computed
            ? callee.property.type === "Literal" && callee.property.value === "now"
            : callee.property.type === "Identifier" && callee.property.name === "now")
        ) {
          context.report({ node, messageId: "useClock" });
        }
      },
    };
  },
};
```

Import the rule into your flat config and add the following entry to its config array:

```js
{
  files: ["src/domain/**/*.ts"],
  plugins: { local: { rules: { "use-clock": useClock } } },
  rules: { "local/use-clock": "error" },
}
```

```js
// eslint-rules/use-clock.test.mjs
import { RuleTester } from "eslint";
import useClock from "./use-clock.mjs";

new RuleTester().run("use-clock", useClock, {
  valid: ["clock.now()", "function read(Date) { return Date.now(); }"],
  invalid: [
    { code: "Date.now()", errors: [{ messageId: "useClock" }] },
    { code: 'Date["now"]()', errors: [{ messageId: "useClock" }] },
  ],
});
```

Run the test with `node eslint-rules/use-clock.test.mjs` after installing dependencies. If the rule relies on TypeScript-specific syntax, configure RuleTester with the project's parser under `languageOptions`.

[Custom rules and RuleTester](https://eslint.org/docs/latest/extend/custom-rules) · [Plugin compatibility](https://eslint.org/blog/2024/05/eslint-compatibility-utilities/)
