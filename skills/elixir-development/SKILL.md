---
name: elixir-development
description: "Build and maintain Elixir applications with Mix, OTP, Phoenix, and Ecto. Use when designing supervised processes, changing web or database logic, or testing Elixir code with ExUnit."
---

# Elixir development

## Work with the project

- Check the project's Elixir and Erlang/OTP pins, `mix.exs`, `mix.lock`, and CI commands. Use the pinned runtime pair. For a new OTP app, `mix new my_app --sup` includes an application supervisor. Run `mix phx.new my_app` only with a compatible Phoenix generator installed.
- Keep parsing and business logic in functions and modules. Use function heads and guards for shape checks, and tagged results for expected failures. With `with`, a nonmatching value is returned as-is unless handled in `else`. Normalize step results or handle each expected failure shape.
- Keep external map keys as strings until validated. Map known input values explicitly to a fixed set of atoms. Avoid atom creation from untrusted data.
- Use `Enum` for small collections and `Stream` when laziness matters. Reduce or write large results incrementally. Collecting an entire stream into a list still materializes the result.

## Choose a process by ownership and lifetime

| Need | Use |
| --- | --- |
| Serialize access to state, own a resource, or handle a mailbox | `GenServer` under a supervisor |
| Read-heavy, node-local data shared across processes | ETS with an explicit table owner and access policy |
| Run bounded concurrent work | `Task.Supervisor` with explicit concurrency, timeout, and result handling |
| Manage workers whose lifetimes are selected at runtime | `DynamicSupervisor`, with `Registry` for local lookup if needed |
| Survive node restarts or provide durable delivery | Persistent storage or a job queue |

A call acknowledges processing. A cast acknowledges neither delivery nor success. Moving slow work from `handle_call/3` to `handle_cast/2` still blocks the server mailbox. Offload slow work and bound how much is in flight. A call timeout can leave work running, so retry side effects only with an idempotency strategy.

```elixir
defmodule MyApp.Counter do
  use GenServer

  def start_link(initial), do: GenServer.start_link(__MODULE__, initial)

  def increment(server), do: GenServer.call(server, :increment)

  @impl true
  def init(initial), do: {:ok, initial}

  @impl true
  def handle_call(:increment, _from, count) do
    next_count = count + 1
    {:reply, next_count, next_count}
  end
end
```

Start static children in dependency order. Use `:one_for_one` for independent children and `:rest_for_one` when later children must restart after an earlier dependency fails. Keep initialization short. Use `handle_continue/2` to defer work past `init/1`, or use a supervised task when the process must remain responsive. Handle routine failures as results and let supervisors restart processes after unexpected failures. Decide how state is recovered after restart.

See [task supervision and process tests](references/otp-and-testing.md) for callback-safe task handling and synchronization.

## Phoenix and Ecto

- Keep authorization and business rules in contexts. Controllers and LiveViews translate HTTP or socket inputs and handle every expected result. Authorize LiveView events and resource access even when the UI hides an action.
- Scope queries to the authenticated account or tenant. Bind external query values with `^`. For search, decide whether wildcard characters such as `%` and `_` are syntax or literals, and implement and test that choice.
- Cast only writable attributes and assign owner or role fields from trusted context. Enforce data invariants with database constraints and map expected violations through changeset constraints. Validation before a write cannot prevent a race.
- Use `Ecto.Multi` for related database writes that must commit together. External side effects have a separate lifecycle. Enqueue durable work transactionally when the effect must follow the commit.
- Put deployment-specific settings and secrets in `config/runtime.exs`, with explicit startup failure for missing required settings. Exercise the release startup path when changing runtime configuration.

## Verify

Run `mix format --check-formatted` and `mix test` using the project's configured aliases and test services. Run an individual test with `mix test test/path_test.exs:42`. For database tests, use the project's SQL Sandbox setup and grant spawned processes access before they query.

[Supervisor](https://hexdocs.pm/elixir/Supervisor.html) · [Phoenix guides](https://hexdocs.pm/phoenix/overview.html) · [Ecto changesets](https://hexdocs.pm/ecto/Ecto.Changeset.html)
