---
name: kubernetes-orchestration
description: Deploy, configure, and troubleshoot Kubernetes workloads and services. Use when editing manifests or Kustomize overlays, planning rollouts or autoscaling, or diagnosing scheduling, health, and routing problems.
---

# Kubernetes workloads

## Establish the target

- Confirm the kubeconfig context, namespace, deployment owner, and manifest source. Use the repository's Helm, Kustomize, GitOps, or CI workflow when it owns the resource. For live commands, set `--context` and `-n` explicitly.
- Check the target cluster's APIs and installed controllers with `kubectl api-resources` and the relevant classes or CRDs. Use a client and rendering tool compatible with the cluster and CI.
- Use a Deployment for replaceable replicas, a StatefulSet when stable identity or per-replica storage matters, a DaemonSet for per-node work, and a Job or CronJob for finite work.

## Configure the workload

- Use an image digest for reproducible rollouts. Keep Deployment selectors stable, match them to Pod template labels, and check that the Service selects only the intended Pods.
- Set realistic CPU and memory requests from observed usage and scheduling needs. Set memory limits with headroom and tune CPU limits to match policy and throttling tolerance. For utilization-based HPA, set requests for each container contributing to the resource metric, and verify the metrics API and scaling headroom. Let the HPA own the replica count, including planning the handoff from a declarative `replicas` field.
- Use readiness to control serving traffic. Use liveness when restarting the container can recover it, and keep shared dependency failures out of liveness checks. Add a startup probe when initialization would otherwise trip liveness or readiness. Give the process time to drain and handle SIGTERM.
- Choose rolling update settings based on spare capacity and acceptable downtime. Add a PodDisruptionBudget when replicated workloads need protection during voluntary evictions. Size it so maintenance can proceed. Deployment rollout availability is controlled by the Deployment strategy.
- Run compatible workloads as non-root, drop unnecessary capabilities, use `RuntimeDefault` seccomp, and disable service account token mounting where the workload needs no API access. Use least-privilege RBAC and NetworkPolicy where the CNI enforces it.
- Put non-sensitive configuration in ConfigMaps. Reference existing Secrets or integrate with the platform's secret manager. Kubernetes Secret values are base64-encoded in `data`. Verify encryption at rest and restrict API and Pod access. Values injected as environment variables require Pod replacement to refresh.

## Route traffic

Use ClusterIP for internal traffic. For external HTTP, use Gateway API where a supported controller and the required resources are installed. Otherwise use `networking.k8s.io/v1` Ingress with a supported controller, explicit class, and TLS. Ingress is frozen, and the community Ingress NGINX controller is retired. Check controller-specific features and TLS termination before migrating. Use LoadBalancer where the platform provides the required L4 exposure.

See [manifest examples](references/manifests.md) for a Deployment, Service, TLS Ingress, HPA, and Kustomize overlay.

## Validate and roll out

Substitute the verified context, namespace, and overlay. Render with the same version as deployment automation. Keep Secret-bearing output out of logs.

```sh
kubectl kustomize overlays/production
kubectl --context "$context" -n "$namespace" apply -k overlays/production --dry-run=server
kubectl --context "$context" -n "$namespace" diff -k overlays/production
```

Server dry run checks API and admission handling. Diff exits 0 for no differences, 1 for changes, and above 1 for errors. Review the changes before using the normal deployment workflow. Check `kubectl rollout status deployment/api --timeout=5m` and verify the actual request path. If reverting under GitOps, revert the desired configuration. For a directly managed Deployment, `kubectl rollout undo` reverts a retained Pod template revision. Check configuration, database, and other resource changes separately.

## Diagnose by symptom

Use these commands with the verified context and namespace.

| Symptom | Inspect first |
| --- | --- |
| Pending Pods | `kubectl describe pod "$pod"` for scheduler events, requests, taints, affinity, quota, and unbound storage. |
| Restarts or failed startup | `kubectl logs "$pod" -c "$container" --previous --tail=100` and Pod status for exit reasons, OOM kills, and probe failures. |
| Service has no traffic | `kubectl get endpointslice -l kubernetes.io/service-name=api` and inspect endpoint readiness, Service selectors, and target ports. Then check DNS, policy, and the routing controller. |
| HPA reports unknown metrics | `kubectl describe hpa api` and `kubectl top pods` for resource metrics availability. Check requests and the appropriate metrics adapter for custom or external metrics. |

[Kubernetes workloads](https://kubernetes.io/docs/concepts/workloads/) · [Ingress NGINX retirement](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/) · [Kustomize](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/)
