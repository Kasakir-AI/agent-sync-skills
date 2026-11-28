---
name: php-development
description: Develop and maintain PHP applications with Composer, typed code, and automated tests. Use when editing PHP packages or applications, changing dependencies, upgrading PHP, or diagnosing runtime and test failures.
---

# PHP development

## Establish the runtime contract

- Read `composer.json`, `composer.lock` if present, and the CI and deployment runtime definitions. Check `php -v` and `php -m` for the shell in use. CLI PHP and FPM or container PHP can have different versions, extensions, and configuration.
- Write code for the lowest supported PHP runtime. Check the [PHP support schedule](https://www.php.net/supported-versions.php) when selecting a baseline or planning an upgrade. Match framework and test-runner features to the project's installed versions.
- Declare PHP and required `ext-*` packages in Composer. `config.platform` can model the deployment baseline for dependency resolution. Check the actual runtime separately.

## Manage dependencies

- Use `composer install` for an application with a lockfile. Change a dependency deliberately with `composer require` or a scoped `composer update vendor/package`, then review the lockfile changes. Declare libraries used directly even if they are currently installed transitively.
- Map namespaces to case-sensitive file paths with PSR-4, for example `App\` to `src/` and `App\Tests\` to `tests/` in `autoload-dev`. Load the application through the Composer autoloader or the framework bootstrap.
- Treat Composer plugins and scripts as executable code. Review the project and allowlist before enabling them. Use `--no-plugins --no-scripts` for an initial install when inspecting an untrusted project in isolation. Keep TLS verification and platform checks enabled.

## Edit application code

- Follow the project's framework conventions for routing, validation, dependency injection, error handling, and persistence. Inject dependencies explicitly at boundaries. Introduce an interface when callers need a contract independent of an implementation.
- Add native types and declare properties. For new files in a strict codebase, use `declare(strict_types=1)`. Scalar argument checking depends on the calling file, so still parse and validate HTTP, queue, and configuration input. Check callers before tightening an existing public signature. Parameter names matter to callers using named arguments.
- Use backed enums for closed sets and readonly properties for data that should be assigned once, where supported. Readonly is shallow for object-valued properties. Keep typed representations behind the boundary that parses raw input.
- Use bound SQL parameters for values, allowlists for dynamic identifiers, and transactions for writes that must succeed together. Use the framework's context-aware escaping, password hashing, and authorization checks. Keep credentials in the runtime's secret store and redact sensitive inputs and exception details from responses and logs.
- Translate expected failures at the HTTP, CLI, or queue boundary. Preserve the cause when wrapping exceptions, and return safe messages to callers. Log unexpected failures once through the application's configured handler.

See [typed PHP and PHPUnit examples](references/typed-code-and-tests.md) for a value object and a matching test.

## Verify changes

Run the project's Composer scripts or CI commands first. Apply these checks where the tools are configured.

```sh
composer validate --strict
composer audit
php -l src/ChangedFile.php
./vendor/bin/phpunit
./vendor/bin/phpstan analyse
```

Run `composer check-platform-reqs --no-dev` on a production artifact with dependencies installed in the target runtime. It checks the real platform, including required extensions. Test rejected input and changed behavior at the appropriate boundary. For an upgrade, test the lowest and target supported runtimes, and check deprecations before raising package constraints.

[Composer commands](https://getcomposer.org/doc/03-cli.md) · [PHP standards](https://www.php-fig.org/psr/) · [PHPUnit compatibility](https://phpunit.de/supported-versions.html)
