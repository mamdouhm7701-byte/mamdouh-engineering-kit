# Go adapter

<!-- kit:mamdouh-engineering-kit -->

## Bootstrap and lifecycle

- Inspect `main` packages, server construction, signal handling, context cancellation, graceful shutdown.
- Trace config loading and dependency wiring (manual or fx/wire).

## Middleware / pipeline

- Catalog HTTP middleware chains, interceptors (gRPC), auth wrappers; answer `reference.md` §12.
- Record chain order and early-return / short-circuit behavior.

## Runtime tracing

- Trace: request → middleware → handler → services → repositories/clients → response.
- Include goroutine workers, channel pipelines, and consumer loops when present; note context cancellation paths.
