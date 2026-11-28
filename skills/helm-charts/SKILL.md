---
name: helm-charts
description: Authors, validates, and upgrades Helm charts for Kubernetes. Use when editing chart templates or values, managing dependencies, debugging releases, or planning hooks and migrations.
---

# Helm Charts

## Establish the release contract

- Capture the Helm version, supported Kubernetes versions, release name and namespace, current chart version, and relevant override files. For an existing release, inspect `helm get values` and `helm get manifest` locally. Both can expose sensitive material.
- Keep chart `version` independent of `appVersion`. Bump the chart version when publishing a chart change. Quote `appVersion` and explicitly map it to an image tag only if the chart defines that convention.
- Resolve changed dependencies with `helm dependency update ./chart` and review the resulting lockfile. Use `helm dependency build ./chart` with a present `Chart.lock` in CI to reproduce the locked versions. Verify dependencies according to the repository's packaging policy.
- Document precedence where it matters. Later `-f` files override earlier ones, command-line settings take precedence, and list overrides replace lists. Use values files for reviewable overrides and `--set-string` when a CLI value must stay a string.

## Write predictable templates

- Prefix named templates with the chart name because helpers are global across a chart and its dependencies. Use `include` with `nindent` for multi-line YAML. Use `$` to access the root context when `with` or `range` changes the current scope. Pass required context explicitly when including helpers with a custom dictionary.
- Keep selector labels stable across upgrades. Match them in pod template labels and wire Services to the same intended pods. Keep chart and application version labels out of selectors. Review resource names in old and new manifests to catch unintended replacements.
- Define values types, required keys, and constraints in `values.schema.json`. Use `quote` where the Kubernetes API expects strings and preserve numeric and boolean types elsewhere. Helm's `default` treats false and zero as empty, so put defaults in `values.yaml` or check key presence when these values are meaningful.
- Prefer deterministic rendering. If a chart uses `lookup`, handle missing objects and test both offline rendering and the cluster-aware path. Use pod-template checksums for chart-managed config when a change should trigger a rollout.
- Reference pre-existing Secrets or the platform's secret-management integration. Rendered manifests, release storage, dry runs, and saved test output can expose raw values.

## Validate install and upgrade paths

Run with representative values, including disabled optional features and meaningful false or zero settings. Build dependencies first when the chart has dependencies.

```sh
helm lint ./chart --strict -f values-ci.yaml
helm template demo ./chart -n chart-test -f values-ci.yaml
```

- Validate rendered manifests against the target Kubernetes APIs and admission policies. Where available, use a test cluster and server-side validation with prerequisites such as namespaces and CRDs already present. Use a server dry run when the render depends on cluster lookups. Treat dry-run output as sensitive and use `--hide-secret` where supported.
- For release changes, install the prior chart in a disposable namespace, then upgrade to the candidate with realistic overrides. Verify workloads, immutable fields, hooks, chart tests (`helm test demo -n chart-test`), and the intended value-merge behavior. Choose explicit reset or reuse semantics where historical values would affect the result.
- Check `helm upgrade --help` for the installed major version. Helm 3 uses `--atomic` for automatic rollback on an upgrade failure. Helm 4 uses `--rollback-on-failure`. Set a bounded wait and timeout, and include waiting for ordinary Jobs if the release depends on them. A manifest rollback does not reverse database or other external mutations.
- Use hooks only when tied to a release lifecycle event. Plan what runs during install, upgrade, and rollback, what credentials already exist at each phase, and how logs and completed Jobs are retained.

See [template and lifecycle patterns](references/templates-and-lifecycle.md) and the [Helm upgrade reference](https://helm.sh/docs/helm/helm_upgrade/).
