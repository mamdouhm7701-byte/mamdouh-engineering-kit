# React / Next.js adapter

<!-- kit:mamdouh-engineering-kit -->

## Bootstrap and lifecycle

- Inspect app entry (`main.tsx`, `_app`, `layout.tsx`), providers, server/client boundaries.
- Trace routing (pages or app router) and instrumentation hooks.

## Middleware / pipeline

- Catalog Next.js middleware, route handlers, auth wrappers, RSC/server action boundaries; answer `reference.md` §12.
- Distinguish edge middleware vs layout guards vs client-only checks.

## Runtime tracing

- Trace: navigation/action → route/layout → data fetch/server action → API → UI render/error boundary.
- Include client state stores, suspense boundaries, and revalidation paths when present.
