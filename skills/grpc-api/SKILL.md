---
name: grpc-api
description: Designs and implements gRPC APIs with Protocol Buffers. Use when evolving a proto contract, generating stubs, implementing client or server RPCs, or debugging streaming, deadlines, and status codes.
---

# gRPC API Development

## Design the contract

1. Inspect the published descriptors, code generation configuration, supported clients, and any gateway. Update the schema first and regenerate stubs with the project's pinned compiler and plugins. Compare against the released schema with the project's compatibility checker, such as `buf breaking`.
2. Use stable package and service names. Give methods their own request and response types when their fields may evolve independently. Use `google.protobuf.Timestamp` and `Duration` for instants and elapsed time. Use presence-aware fields where absence and the zero value differ, such as `optional` scalars in proto3. For partial updates, define field-mask semantics, including clearing values.
3. Add fields with new numbers. Reserve both names and numbers of removed fields, including removed enum values. Keep a zero unspecified enum value for new proto3 enums. Check generated API and ProtoJSON compatibility as well as binary compatibility. A field rename can break JSON users even when the wire tag stays stable.

## Select the RPC shape

| Shape | Use it for | Design requirement |
| --- | --- | --- |
| Unary | A bounded operation or a paginated collection | Bound response size and use opaque page tokens for stable pagination. |
| Server streaming | Incremental results or subscriptions | Define termination, cancellation, and resume behavior if reconnects can lose data. |
| Client streaming | Bounded incremental uploads or aggregates | Define limits and whether partial writes survive failure. |
| Bidirectional streaming | A conversation with independent input and output | Read and write concurrently as supported by the runtime. Define half-close and message ordering. |

Process streams incrementally. Respect backpressure and cancellation, bound queued messages and total work, and avoid retaining all items for a final acknowledgement. For browsers, verify the capabilities of the chosen gRPC-Web transport or gateway before promising streaming features.

## Configure clients and servers

- Reuse channels. Set a realistic deadline on each unary RPC and define connection lifetime and idle behavior for long-lived streams. Propagate the remaining request budget to downstream RPCs and cancel child work when the caller leaves.
- Use TLS with hostname verification across network boundaries. Apply mTLS where peer identity is required. Authenticate metadata over the protected channel and enforce authorization per operation and resource.
- Configure retries per method only when replay is safe or the server implements deduplication with an idempotency key. Use bounded attempts, backoff, and the original deadline budget. A timeout or unavailable response can leave the outcome of a write unknown to the client.
- Register the standard gRPC health service for readiness. On shutdown, mark the service unavailable for new work, drain active RPCs with a time bound, then force termination if necessary. Keep reflection limited to endpoints and callers that need it.
- Set message size and concurrency limits explicitly when defaults are unsuitable. Measure before enabling compression. Record method, status, and latency without logging credentials or payloads.

## Map statuses at the boundary

| Status | Return it when |
| --- | --- |
| `INVALID_ARGUMENT` | Input is invalid independently of server state. |
| `FAILED_PRECONDITION` | Current state must change before the request can succeed. |
| `NOT_FOUND` / `ALREADY_EXISTS` | A required resource is absent or a create conflicts with an existing resource. |
| `UNAUTHENTICATED` / `PERMISSION_DENIED` | Credentials are missing or invalid, or the identified caller lacks access, respectively. |
| `RESOURCE_EXHAUSTED` | A rate, quota, or resource limit was reached. |
| `ABORTED` | A conflict requires retrying the enclosing operation. |
| `UNAVAILABLE` | The service cannot handle the call temporarily. |
| `INTERNAL` | An unexpected server failure occurred. Return a safe message and retain details in server diagnostics. |

## Verify the wire behavior

Test generated clients against the running server. Cover deadlines, cancellation, authorization, error status, stream half-close, and failure partway through a stream. For a public contract change, run an older client against the updated server.

See the [example proto contract](references/proto-contract.md), [grpc-js implementation patterns](references/grpc-js.md), the [gRPC deadline guide](https://grpc.io/docs/guides/deadlines/), and [Protocol Buffers compatibility guidance](https://protobuf.dev/best-practices/dos-donts/).
