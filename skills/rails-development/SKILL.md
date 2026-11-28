---
name: rails-development
description: Guides Rails application development across controllers, Active Record, and Active Job. Use when adding routes or models, changing a database schema, diagnosing N+1 queries, or testing jobs and requests.
---

# Rails Development

Check the Rails and Ruby versions in the lockfile and project configuration. Follow the app's routes, authentication, authorization, queue adapter, serializers, and test framework. Use the migration superclass produced by that app's generator.

## HTTP and authorization

- Route with `resources` and declare the actions the app implements. Check the route with `bin/rails routes`.
- Authenticate and authorize each read or write. Load records through the current account or the policy scope before performing record-level authorization. Strong Parameters limits fields for mass assignment.
- Use `params.expect` when the installed Rails supports it. For older apps, check that the required container is an `ActionController::Parameters` before calling `permit`. Allowlist assignable fields, and derive ownership and privileges from authenticated state.
- Render a field allowlist or use the app's serializer. Keep CSRF protection for browser flows using cookie authentication. Test malformed parameters and attempts to read or change another account's records.

```ruby
# This example assumes account membership grants project edit rights.
def update
  project = current_account.projects.find(params.expect(:id))
  if project.update(params.expect(project: [:name]))
    render json: project.as_json(only: %i[id name])
  else
    render json: { errors: project.errors.to_hash }, status: 422
  end
end
```

## Model and query decisions

- Use model validations for feedback and database constraints for invariants that must hold across all writers. A uniqueness validation can race. Align normalization, collation, index expressions, and tenant scope. On a unique conflict, handle the matching constraint outside the failed transaction.
- Normalize attributes before validation. For case-insensitive keys, decide how to handle existing rows and bulk writers, then enforce the same rule in the database.
- Use chained relations and bound predicates. Escape wildcard characters with `sanitize_sql_like` when an input should match literally inside a `LIKE` pattern.
- Use `preload` for separate association queries. Use `includes` when appropriate and inspect the SQL if the association is filtered. Use `eager_load` when a join is intended. Enable `strict_loading` in focused tests to catch accidental lazy loads.
- Use a preloaded association's `size` when you need the number of loaded records. If you only need counts for many parents, use a grouped aggregate or a correctly backfilled counter cache.
- Use bounded batches for large scans. Check whether `update_all`, `delete_all`, or bulk insertion bypasses callbacks or validations your app depends on.

## Migrations, transactions and jobs

- For a large table, check the database's lock and rewrite behavior. Roll out compatible code, backfill in restartable batches, and enforce validated constraints in follow-up migrations. Review the generated schema or structure diff.
- Group related database writes in a transaction. Schedule jobs that depend on those rows after the outer transaction commits. Confirm the installed Rails and queue adapter behavior. Use a transactional outbox when the write and later delivery must survive a crash between commit and enqueue.
- Keep jobs safe to retry. Use a stable operation key or a database uniqueness constraint for deduplication. Retry transient failures with bounded backoff and define behavior when the target record has been deleted.
- See [migration, job and testing patterns](references/data-and-jobs.md) for concrete commands.
