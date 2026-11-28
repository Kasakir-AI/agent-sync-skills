# Troubleshooting GitHub Actions

Run these commands with the repository selected. Replace `RUN_ID` with the numeric run ID.

```sh
gh run list --workflow ci.yml --limit 10
gh run view RUN_ID --json event,headSha,status,conclusion,jobs
gh run view RUN_ID --log-failed
gh run watch RUN_ID --exit-status
```

## Missing runs and pending checks

- Verify whether the workflow started at all. For `pull_request`, branch filters match the base branch. If branch and path filters are both present, both must match. Manual dispatch requires the workflow file on the default branch.
- For merge queues, look for a separate run for the merge-group SHA. Confirm the ruleset expects the check actually emitted by the workflow.
- If the workflow ran, inspect job conditions, upstream results, and concurrency state. Check whether an upstream failure skipped the summary.
- Log only selected diagnostic fields. Pass them through step environment variables, then print with a constant format string such as `printf '%s\n' "$EVENT_NAME"`.

## Permissions and identity

- Read the run's token permissions and compare them to the failing endpoint. Fork restrictions, event type, caller permissions, organization policy, and pending environment approvals can all affect access.
- For OIDC, verify the provider's expected claims and the job's `id-token` permission. Keep raw identity tokens out of diagnostics.
- If an action upgrade fails, check its declared inputs, runtime, runner requirements, and platform support. Verify that the stored SHA resolves to the intended source commit, including when the release tag is annotated.

## Cache, artifacts, and services

- Confirm the lockfile exists after checkout and that the key uses its actual path. Check the restored path and cache scope. PR runs can read eligible base branch caches, while caches created on a PR merge ref have narrower scope.
- If an artifact is missing, inspect the producing step's output path, name, retention, and conclusion. Cross-run downloads additionally need the source run ID and suitable permissions.
- For service containers on a Linux runner, host-based jobs connect to mapped host ports. Container jobs use the service label as the hostname. Check service readiness before starting integration tests.
- When the job is slow, compare setup, dependency installation, and test durations before changing caching or job parallelism.

## Deployments

Compare the deployed digest with the build output and inspect readiness and rollout events. Bound smoke-test attempts and per-request timeouts. If rollback is needed, follow the application's recovery procedure and check data migration compatibility before redeploying an earlier artifact.
