---
name: github-actions
description: Designs, secures, and troubleshoots GitHub Actions workflows. Use when changing CI, required status checks, reusable workflows, artifact handoffs, or deployment jobs.
---

# GitHub Actions

## Design the workflow

1. Read the existing workflows, repository rulesets, and runner configuration. Identify the events, commits, required check names, and trust level each job serves.
2. Run fork PR tests on `pull_request` with read-only permissions and isolated runners. If the repository uses a merge queue, include `merge_group` in workflows that supply required checks. Gate releases separately on a trusted event and ref.
3. Keep required workflow triggers broad enough to start for every merge candidate. Workflow-level path, branch, or commit-message skips can leave a required check pending. If you select jobs by changed paths, make a stable summary check enforce which jobs were intentionally skipped.
4. Set job timeouts. Use matrix jobs for supported environments and independently runnable shards. Cancel superseded CI for the same PR. Serialize deployments by target and enable cancellation only if interruption is safe. Concurrency groups are repository-wide and default pending-run behavior can replace an older pending run, so verify queue settings if every deployment must run.
5. Validate with the repository's workflow linter (for example `actionlint`) and inspect a real run on the target event. Check both the passing path and how failed, skipped, or cancelled jobs affect the gate.

## Protect the trust boundary

- Set explicit token permissions. Start with `permissions: {}` and grant each job the scopes it needs, typically `contents: read` for checkout. Job-level permissions replace workflow-level permissions. Use `persist-credentials: false` for checkout when later steps need no Git authentication.
- Pin external actions and reusable workflows to verified full commit SHAs. Resolve tags in the upstream repository and review the source and release notes. Check JavaScript action runtimes, runner versions, and GitHub Enterprise Server support before upgrading.
- Keep `pull_request_target`, privileged `workflow_run`, and deployment jobs on trusted code. Treat PR artifacts and caches as untrusted input. A successful upstream job does not make its outputs safe to execute or deploy.
- Pass event data into shell steps through `env:` and quote shell expansions. Keep event data out of shell source, command evaluation, and hand-built environment-file records. Avoid printing whole contexts, secrets, or credential-bearing command lines.
- Grant `id-token: write` only to jobs that need OIDC. Restrict the provider trust policy to the expected identity claims, including the appropriate repository and ref or environment and the intended audience. Use environment protection for production and trigger deployments from a trusted build of the tested commit.
- Keep untrusted PRs off persistent self-hosted runners. Where self-hosting is necessary, isolate workloads and dispose of the runner environment after each untrusted job.

## Require a stable result

Add this job to a workflow with mandatory jobs named `lint` and `test`. Configure branch protection to require `ci-pass` and keep that name unique across workflows. This works when `test` expands to a matrix.

```yaml
  ci-pass:
    name: ci-pass
    runs-on: ubuntu-latest
    needs: [lint, test]
    if: ${{ always() }}
    permissions: {}
    timeout-minutes: 5
    steps:
      - name: Require all mandatory jobs to succeed
        env:
          LINT_RESULT: ${{ needs.lint.result }}
          TEST_RESULT: ${{ needs.test.result }}
        run: test "$LINT_RESULT" = success && test "$TEST_RESULT" = success
```

Avoid `continue-on-error` on required work. If some jobs are optional, explicitly model which ones should run and accept `skipped` only for those cases.

## Share build data

- Use `$GITHUB_OUTPUT` and job outputs for small, non-sensitive metadata. Use immutable, uniquely named artifacts for binaries and reports. Include the matrix dimension in artifact names when jobs upload independently.
- Cache package-manager downloads using the platform, toolchain where relevant, and the actual lockfile. Keep install and lockfile verification in the workflow. Keep secrets and release deliverables out of caches.
- Use `workflow_call` for shared jobs and composite actions for shared steps. Declare typed inputs, explicit secrets, and outputs. Called workflows can narrow caller permissions. Environment secrets are resolved by the job that declares the environment.
- Promote the same tested artifact across environments. For handoffs across workflows, verify the source run and commit, and verify provenance or a trusted digest before introducing credentials.

See the [review checklist](references/review-checklist.md) and [troubleshooting commands](references/troubleshooting.md). For platform rules, consult the [secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) and [required checks troubleshooting](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks).
