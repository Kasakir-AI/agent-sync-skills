# Helm Template and Lifecycle Patterns

## Share stable selectors

Define a chart-prefixed helper in `templates/_helpers.tpl`. These example labels assume a chart with one workload.

```gotemplate
{{- define "demo.selectorLabels" -}}
app.kubernetes.io/name: demo
app.kubernetes.io/instance: {{ .Release.Name | quote }}
{{- end }}
```

In a Deployment, include it under both the selector and pod template labels.

```gotemplate
spec:
  selector:
    matchLabels:
      {{- include "demo.selectorLabels" . | nindent 6 }}
  template:
    metadata:
      labels:
        {{- include "demo.selectorLabels" . | nindent 8 }}
      annotations:
        checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum | quote }}
```

The checksum example assumes that the chart owns `templates/configmap.yaml`. A Service can use the same selector helper under `spec.selector` with `nindent 4`. For a chart with multiple workloads, include a stable workload-specific label to prevent selectors from overlapping.

## Plan hooks and CRDs

- A `pre-install` Job runs before ordinary release resources exist. Only use that hook when its prerequisites already exist or are created by earlier hooks. Give hooks explicit weights when ordering matters.
- Make migration Jobs bounded and safe to rerun. Use a compatible migration sequence if earlier app versions may need to run after failure. Keep failure logs available long enough to diagnose an unsuccessful hook.
- Hook resources have their own lifecycle. Choose `helm.sh/hook-delete-policy` and, for Jobs, consider a TTL. Use `before-hook-creation` when a stable name needs to be reused. `hook-succeeded` can remove useful evidence before it is collected.
- Place install-only CRD definitions in `crds/` when the chart owns initial provisioning. Helm does not template these files or manage their upgrade and deletion. Plan CRD upgrades and migration of stored versions separately.

## Inspect a failed release

```sh
helm status demo -n chart-test
helm history demo -n chart-test
helm get hooks demo -n chart-test
kubectl -n chart-test get events --sort-by=.metadata.creationTimestamp
```

Distinguish schema or template errors from admission denials, hook failures, and workloads that applied but did not become ready. Inspect the relevant pod or Job and its logs. Before any rollback, compare the target revision and application state with changes the failed revision may already have made.
