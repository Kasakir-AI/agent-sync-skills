# Rails migrations, jobs and tests

## PostgreSQL constraints on live tables

Generate a dedicated migration with `bin/rails generate migration AddUniqueProjectSlugIndex`. Keep its generated superclass version and add the concurrent index inside the class:

```ruby
# In the generated migration class
disable_ddl_transaction!

def up
  add_index :projects, [:account_id, :slug], unique: true, algorithm: :concurrently
end

def down
  remove_index :projects, column: [:account_id, :slug], algorithm: :concurrently
end
```

Check for conflicting rows before building a unique index. An interrupted build can leave an invalid index. Inspect the database state and remove the invalid index before retrying. For new foreign keys on populated tables with the PostgreSQL adapter, consider `add_foreign_key ..., validate: false` followed by `validate_foreign_key` in a later migration. Test the forward path and the stated rollback procedure.

## Active Job delivery

On Rails versions that support this transaction setting, enable it for jobs that require committed records:

```ruby
class RebuildProjectSummaryJob < ApplicationJob
  self.enqueue_after_transaction_commit = true
  retry_on ActiveRecord::Deadlocked, attempts: 3

  def perform(project_id)
    project = Project.find_by(id: project_id)
    project&.rebuild_summary!
  end
end
```

This example assumes `rebuild_summary!` replaces a derived summary safely on repeated calls. On older versions, use an `after_commit` on the relevant write or another verified post-commit integration. Check the configured workers, durable queue, and retry policy. Passing an ID allows explicit missing-row handling. A job passed a record via GlobalID can instead fail during deserialization before `perform` runs.

## Verify the behavior

- Run `bin/rails test` for the built-in suite or `bundle exec rspec` for an existing RSpec suite. Match the repository's setup and run a focused path first.
- Use request tests for response status and payload, bad input, and access control. Exercise database constraints against the application's real adapter.
- Use Active Job test helpers to verify enqueued arguments and run the job to verify the effect. Cover retries or repeated execution when relevant. If exercising transaction boundaries, confirm the test harness actually commits and rolls back the writes.
- Use `bin/rails zeitwerk:check` after namespace or autoloading changes, and run the project's lint command if configured.

- [Action Controller and Strong Parameters](https://guides.rubyonrails.org/action_controller_overview.html)
- [Active Record migrations](https://guides.rubyonrails.org/active_record_migrations.html)
- [Active Job and transaction timing](https://guides.rubyonrails.org/active_job_basics.html)
