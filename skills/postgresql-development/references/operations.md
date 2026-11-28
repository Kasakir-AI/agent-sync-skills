# PostgreSQL operations

## Add a required column on a live table

After adding the nullable column, deploy writers that populate it and backfill existing rows in primary-key batches. Keep the backfill predicate idempotent. Once all writers populate it, enforce the invariant in separate steps.

```sql
ALTER TABLE accounts
  ADD CONSTRAINT accounts_region_present CHECK (region IS NOT NULL) NOT VALID;

ALTER TABLE accounts VALIDATE CONSTRAINT accounts_region_present;

ALTER TABLE accounts ALTER COLUMN region SET NOT NULL;
ALTER TABLE accounts DROP CONSTRAINT accounts_region_present;
```

On supported versions, a validated check that proves the column contains no nulls can let `SET NOT NULL` skip the table scan. Keep the check until that command has finished. The lock is still required. A nonvolatile default can often be added without a rewrite. Check the server's ALTER TABLE documentation for the specific change.

For a new uniqueness requirement, clean up conflicts, create a unique index concurrently, then attach it with `ALTER TABLE … ADD CONSTRAINT … UNIQUE USING INDEX` if the index qualifies. Check `pg_index.indisvalid` after a failed concurrent build and remove the invalid index before retrying.

## Connections and vacuum

- Budget server connections across app instances, job workers, administrative access, and any pooler's database/user pairs. Start with observed concurrency and database capacity. Watch client wait time and server saturation before raising limits.
- PgBouncer session mode preserves session features. Transaction mode releases the server connection at transaction end. Use transaction-scoped state there and verify driver compatibility for named protocol prepared statements against the pooler's version and `max_prepared_statements` setting. SQL `PREPARE` and session-level advisory locks require session affinity.
- Restrict listeners to required interfaces, enforce authentication, and use verified TLS on remote links. For libpq, use `sslmode=verify-full` with the appropriate CA. Supply credentials through deployment secrets or a protected password file.
- Check long or idle transactions in `pg_stat_activity`, lock blockers with `pg_blocking_pids(pid)`, and vacuum/analyze activity in `pg_stat_user_tables`. Keep autovacuum enabled. Tune busy tables based on churn and observed lag.
- Treat `work_mem` as a per-operation budget that can be used by multiple nodes and parallel workers. Start with a scoped adjustment for a demonstrated spill. Reserve `VACUUM FULL` for a planned rewrite with sufficient disk and downtime.

## Backup and restore

Use a `pg_dump` client that supports the source server's major version. Use protected libpq service configuration or equivalent connection settings. Write sensitive archives to restricted storage and restore only trusted archives.

```sh
umask 077
pg_dump -Fc -f app.dump app_db
# For a parallel dump, use directory format and a new output path.
pg_dump -Fd -j 4 -f app-dumpdir app_db
# Use a fresh database with the required roles and extension packages available.
createdb -T template0 app_restore_test &&
  pg_restore --exit-on-error -j 4 -d app_restore_test app.dump
```

Run the restore rehearsal against an isolated server and proceed only after the dump succeeds. Confirm ownership and permissions, representative row counts, and key application queries. Parallel restore can leave a partial target after an error. Retry using a fresh target.

A logical dump covers one database. Plan for cluster globals such as roles and tablespaces separately using `pg_dumpall --globals-only` where appropriate. For point-in-time recovery, pair physical base backups with continuous WAL archiving and rehearse reaching a chosen recovery target.

- [ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html)
- [CREATE INDEX](https://www.postgresql.org/docs/current/sql-createindex.html)
- [pg_dump](https://www.postgresql.org/docs/current/app-pgdump.html)
- [PgBouncer pooling modes](https://www.pgbouncer.org/features.html)
