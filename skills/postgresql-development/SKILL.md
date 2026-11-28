---
name: postgresql-development
description: Guides PostgreSQL schema design, query tuning, and database operations. Use when writing SQL, choosing indexes, planning migrations, sizing connection pools, or verifying backups and restores.
---

# PostgreSQL Development

Check the server major version, available extensions, migration runner, and target database before choosing syntax or running commands. Use the app's database driver to bind values. For dynamic identifiers, use an allowlist and the driver's identifier quoting.

## Schema and queries

- Use identity columns for database-assigned numeric IDs and UUIDs for independently generated IDs. Use built-in `gen_random_uuid()` where available.
- Use `timestamptz` for instants and local date/time types for calendar values. Supply the business time zone explicitly when bucketing instants by day or month. Use `numeric` for exact decimals and store the currency separately when amounts can have different currencies.
- Encode invariants with `NOT NULL`, `CHECK`, unique constraints and foreign keys. A `CHECK` accepts SQL null, and ordinary unique constraints allow multiple nulls. Decide what null should mean for each constraint. Choose delete behavior explicitly and check whether the referencing columns need an index.
- Use relational columns for fields that need constraints, joins, or regular filtering. Use `jsonb` for flexible payloads. Containment (`@>`) can use GIN, while a recurring scalar comparison can use an expression index on the actual expression. Validate JSON shape before expanding arrays or casting fields.
- Use CTEs to name query stages. On versions supporting CTE inlining, a side-effect-free CTE referenced once is usually folded into the parent query. Compare plans before forcing `MATERIALIZED` or `NOT MATERIALIZED`.
- Use stable ordering with a unique tie-breaker when paginating. For keyset pagination, use the same columns, direction and null ordering in the cursor predicate and index.
- Keep transactions short. For serialization failures or retryable deadlocks, retry the whole transaction with bounded backoff. Keep external effects outside retryable transactions or record them transactionally for later delivery.

## Tune with evidence

1. Identify representative queries and parameter values. Start with plain `EXPLAIN` where executing the statement could be expensive or change data. Use `EXPLAIN (ANALYZE, BUFFERS)` on a suitable test system for execution measurements. It runs the statement, including writes, triggers and volatile functions.
2. Find the first large estimate error, compare rows and time with loop counts, and inspect buffer reads and sort or hash spills. Review statistics, skew and correlations before raising memory limits. A sequential scan can be the right plan for a large fraction of a table.
3. Choose an index for the observed predicates and ordering. Recheck the same workload and account for write amplification and disk use.

| Pattern | Index considerations |
| --- | --- |
| Equality, range, ordered retrieval | B-tree, usually equality keys first, then range or sort keys |
| Small, repeatedly queried subset | Partial index, with a predicate the planner can prove from the query |
| Read-heavy query with a few projected columns | B-tree with `INCLUDE` if index-only scans help. Heap visibility still matters |
| JSONB containment, arrays, full text, trigram search | GIN with the operator class matching the query |
| Range overlap or nearest-neighbor queries | GiST with the appropriate operator class |

```sql
CREATE INDEX orders_pending_by_customer
    ON orders (customer_id, created_at DESC, id DESC)
    WHERE status = 'pending';

-- Execute via a driver that binds the customer ID to $1.
SELECT id, created_at
FROM orders
WHERE customer_id = $1 AND status = 'pending'
ORDER BY created_at DESC, id DESC
LIMIT 25;
```

A generic prepared plan cannot assume a parameterized status equals a partial index's predicate. Test the same prepared execution path the app uses. Before dropping an apparently unused index, check the statistics interval, replicas, constraint dependencies and infrequent queries.

## Change live schemas

- Check the lock level and rewrite behavior of each DDL statement. A metadata-only column addition still needs a lock. Use a short migration lock timeout and investigate blockers when it expires.
- On large tables, deploy compatible reads and writes first, backfill in bounded, restartable batches, then validate and enforce constraints. Plan for old and new application versions to overlap.
- Build indexes with `CREATE INDEX CONCURRENTLY` where write availability requires it. Run outside a transaction block, account for extra scans and waits, and check for an invalid index after failure. A failed concurrent unique index can still enforce uniqueness.
- For foreign keys and checks on populated tables, consider adding them `NOT VALID` and validating separately. New writes must satisfy the constraint immediately.
- Test rollout and recovery with representative data. See [migration, pooling and recovery examples](references/operations.md).
