# grpc-js Implementation Patterns

Use `@grpc/grpc-js` and the repository's established generated bindings or `@grpc/proto-loader`. The native `grpc` package is deprecated. When dynamically loading a proto, share loader options across client and server. Choose a casing convention, preserve 64-bit integers as strings or a suitable integer type, and test how optional fields appear. Avoid populating default values if the handler relies on object shape to infer presence.

## Bind with TLS

This fragment takes certificate material from the caller as buffers. For mTLS, supply the client trust roots in place of `null` and set the last argument to `true`.

```js
function bindServer(server, address, privateKey, certificateChain) {
  const credentials = grpc.ServerCredentials.createSsl(
    null,
    [{ private_key: privateKey, cert_chain: certificateChain }],
    false,
  );

  return new Promise((resolve, reject) => {
    server.bindAsync(address, credentials, (error, port) => {
      if (error) {
        reject(error);
        return;
      }
      resolve(port);
    });
  });
}
```

Register handlers before binding. Current grpc-js versions start serving upon a successful bind. Clients use `grpc.credentials.createSsl()` for default trust roots or supply the appropriate CA for a private PKI. For local-only tests using plaintext, bind to loopback and keep test credentials local.

## Call with a deadline

```js
const metadata = new grpc.Metadata();
metadata.set("x-request-id", requestId);

client.getUser({ id }, metadata, { deadline: Date.now() + budgetMs }, (error, response) => {
  if (error) {
    handleStatus(error.code, error.details);
    return;
  }
  handleUser(response.user);
});
```

Use the returned call's `cancel()` when the outer request is cancelled. Attach error handling to streams before sending or consuming data. In writable streams, pause when `write()` returns false and resume on `drain`. Make the wait terminate on stream failure or cancellation as well. Use `end()` to half-close successful writes and continue reading the server response for bidirectional calls. In handlers, terminate outstanding work when the call is cancelled and settle unary or client-streaming callbacks once.

For grpc-go clients on versions that support it, prefer `grpc.NewClient` with transport credentials and an explicit target. It performs no network I/O at construction. A successful constructor therefore cannot serve as a readiness check.
