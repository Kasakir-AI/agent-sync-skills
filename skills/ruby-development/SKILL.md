---
name: ruby-development
description: Guides Ruby application, library, and gem development. Use when updating Bundler dependencies, designing Ruby APIs, fixing keyword or block forwarding, handling errors, or adding tests and Rake tasks.
---

# Ruby Development

Match the project's `.ruby-version`, Gemfile Ruby requirement, gemspec `required_ruby_version`, and CI matrix. Check `ruby --version` and the lockfile's `BUNDLED WITH` before debugging dependency or syntax failures.

## Dependencies and entry points

- Use the Gemfile for application dependencies and the gemspec for a gem's public runtime dependencies. Use the application's committed lockfile to reproduce installations. In a gem, follow the repository's lockfile policy and test the supported dependency range, since downstream consumers resolve their own versions.
- Run commands through `bundle exec` or the project's binstubs. For a dependency change, inspect the lockfile and update the named dependency with `bundle update GEM_NAME` when intentionally refreshing its resolution.
- Put reusable code under `lib/` with a namespaced entry point. Require the standard-library features you use explicitly. Check whether a standard-library gem needs to be declared when targeting multiple Ruby versions.

## Keep API behavior explicit

- Distinguish positional hashes and keywords on Ruby 3. Pass `**options` when a method expects keywords. Use `...` for transparent forwarding on supported Rubies or `*args, **kwargs, &block` when inspecting or transforming arguments.
- Use a block for immediate callbacks; use a lambda when you need a callable with strict arity and a local return. Preserve the block's return value and document whether yielding is optional.
- Use `Hash#fetch` for required keys or defaults where `false` is meaningful. `value || default` substitutes for both `nil` and `false`.
- Use `Data.define` for value objects if the minimum Ruby supports it. It prevents rebinding fields, but mutable members can still change. Use `Struct` if fields are meant to be reassigned or the project supports older runtimes.
- Keep dispatch explicit. Prefer named methods or `define_method` for a known set of methods. If a proxy needs `method_missing`, implement matching `respond_to_missing?`, preserve arguments and blocks, and call `super` for unknown methods. Use an allowlist when external input selects an operation.
- When using `case/in` with potentially unmatched input, provide an `else` branch or deliberately let `NoMatchingPatternError` surface.

## Errors and external boundaries

Rescue exceptions you can handle. Preserve the underlying cause when translating a dependency failure. Use a bare `raise` to re-raise the current exception and its backtrace. Use block-based resource APIs such as `File.open` and `Tempfile.create`, or `ensure` when cleanup is manual.

```ruby
require "json"

module Report
  class InvalidPayload < StandardError; end

  def self.parse(body)
    data = JSON.parse(body)
    unless data.is_a?(Hash)
      raise InvalidPayload, "Expected a JSON object"
    end

    data
  rescue JSON::ParserError
    raise InvalidPayload, "Invalid JSON"
  end
end
```

The translated error keeps the parser exception as its cause. Log only safe context at the boundary. For outbound calls, use timeouts and verified TLS. Limit retries to transient failures and safe-to-repeat operations. Pass command arguments separately when spawning subprocesses and keep command selection under application control.

## Verify

Run the focused test with the project's framework, then run its configured lint and test tasks. Cover boundary inputs and observable behavior. For public gems, verify the entry point and packaged files with the Ruby versions declared in the gemspec. See [gem, task, and test examples](references/project-workflows.md).
