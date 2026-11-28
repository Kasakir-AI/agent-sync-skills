# Ruby project workflows

## Check a gem as a consumer

- Build with `gem build my_gem.gemspec`. Inspect the package contents and install it into an isolated gem home or clean test environment.
- Run a smoke test that requires the installed entry point and exercises one public call. For CLI gems, run the installed executable with a harmless command.
- Verify runtime dependencies are declared in the gemspec. Files needed at runtime, executables and applicable documentation or licenses belong in the package. Test fixtures, local environment files and credentials should stay out.
- For native extensions, verify the supported Ruby and platform matrix on the installed package.

## Run tests and expose a Rake task

Use the project's existing test setup. For example, `bundle exec rspec spec/report_spec.rb` runs one RSpec file. Run `bundle exec ruby -Itest test/report_test.rb` for a directly runnable Minitest file, or use the repo's test task if it requires setup.

```ruby
# Rakefile for a project with RSpec
require "rspec/core/rake_task"

RSpec::Core::RakeTask.new(:spec)
task default: :spec
```

Run `bundle exec rake -T` to find described tasks, then `bundle exec rake spec`. Give maintenance tasks a description and make their environment and target explicit. Load the application in tasks that need it, rather than at task discovery time.

## Forward a call with keywords

```ruby
class Notifier
  def initialize(delivery)
    @delivery = delivery
  end

  def deliver(*args, **kwargs, &block)
    @delivery.deliver(*args, **kwargs, &block)
  end
end
```

Use a small fake or verifying double to check that a call preserves positional arguments, required keywords and the block when the wrapper promises transparent forwarding. When translating errors, assert the public exception and cause. Exercise false, missing, and empty input separately whenever they have different meanings.

- [Ruby argument syntax](https://docs.ruby-lang.org/en/master/syntax/methods_rdoc.html)
- [Bundler update](https://bundler.io/man/bundle-update.1.html)
- [RubyGems specification reference](https://guides.rubygems.org/specification-reference/)
