# Task supervision and process tests

## Supervised work

Start `{Task.Supervisor, name: MyApp.TaskSupervisor}` in the application tree. For a bounded batch of independent items, consume the stream and handle both successful and failed tasks:

```elixir
Task.Supervisor.async_stream_nolink(
  MyApp.TaskSupervisor,
  items,
  &MyApp.Work.process/1,
  max_concurrency: 4,
  ordered: false,
  timeout: 5_000,
  on_timeout: :kill_task
)
|> Enum.each(fn
  {:ok, result} -> MyApp.Work.record_result(result)
  {:exit, reason} -> MyApp.Work.record_failure(reason)
end)
```

Carry the item identifier in successful results if result order matters to the consumer. If retries need the original item after a process crash, track job identity separately or use a durable queue.

When starting a task from a GenServer with `Task.Supervisor.async_nolink/2,3`, track its monitor ref. Handle both `{ref, result}` and `{:DOWN, ref, :process, pid, reason}` in `handle_info/2`. Remove the ref from your state when the task finishes and call `Process.demonitor(ref, [:flush])` after receiving its result. Arrange a timeout and clear the pending entry on completion. Avoid `Task.await/2` in a server callback.

Start on-demand workers with `DynamicSupervisor.start_child(MyApp.WorkerSupervisor, {MyApp.Worker, opts})`. Use the returned PID or a Registry key for identity. Static child-spec IDs do not enforce uniqueness under a DynamicSupervisor. Set the restart policy according to whether workers should be restarted after they finish.

## ExUnit and database isolation

For the counter defined in the skill, start a fresh unnamed process under each test's supervisor:

```elixir
defmodule MyApp.CounterTest do
  use ExUnit.Case, async: true

  test "increments and replies with the new value" do
    counter = start_supervised!({MyApp.Counter, 0})

    assert MyApp.Counter.increment(counter) == 1
    assert MyApp.Counter.increment(counter) == 2
  end
end
```

Coordinate background work with replies, `assert_receive`, or process monitors. Sleep-based assertions can pass or fail depending on scheduling. Keep tests that modify application environment or other global state synchronous and restore the previous value.

In a project using the Ecto SQL sandbox pool and manual mode, prefer the generated DataCase setup. A common setup calls `Sandbox.start_owner!(Repo, shared: not tags[:async])` and registers `Sandbox.stop_owner(owner)` in `on_exit/1`. For async tests, grant worker processes explicit access with `Sandbox.allow(Repo, owner, worker)` before they query. If a worker queries during startup, use a start gate or a supported shared setup in a synchronous test. Finish database-using workers before releasing the sandbox owner.

[Task.Supervisor](https://hexdocs.pm/elixir/Task.Supervisor.html) · [Ecto SQL Sandbox](https://hexdocs.pm/ecto_sql/Ecto.Adapters.SQL.Sandbox.html)
