# Workflow Review Checklist

- [ ] Each event runs on the intended ref and commit. Required checks also run for merge-queue commits when the queue is enabled.
- [ ] A stable, uniquely named summary check rejects failed, cancelled, and unexpectedly skipped mandatory jobs. Branch filters and workflow-level skips cannot strand it.
- [ ] Jobs that run PR code get the minimum token permissions and use isolated runner environments. Privileged jobs use trusted source, artifacts, and dependency inputs.
- [ ] External actions and workflows reference verified upstream commits. Review action inputs and runtime compatibility when updating those pins.
- [ ] Shell steps treat event strings as data. Outputs and logs contain no credentials, and deployment credentials are available only inside the protected job.
- [ ] Cloud identity policies restrict the repository, ref or environment, and audience. Deployment concurrency matches the target and preserves a correct state if runs are cancelled.
- [ ] Artifacts identify their producing run and commit, use unique names across matrix jobs, and have appropriate retention. Deployments verify the artifact and check application health.
- [ ] Cache keys include relevant platform and lockfile inputs. Install and verification still work on a cold cache.
