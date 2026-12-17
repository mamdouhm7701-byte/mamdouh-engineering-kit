# FastAPI adapter

<!-- kit:mamdouh-engineering-kit -->

## Bootstrap and lifecycle

- Inspect ASGI app creation, lifespan/startup/shutdown handlers, router includes, dependency overrides.
- Trace settings/env loading cited by the app factory.

## Middleware / pipeline

- Catalog middleware, dependencies, security schemes, exception handlers; answer `reference.md` §12.
- Distinguish app-level middleware vs route dependencies vs router-level dependencies.

## Runtime tracing

- Trace: request → middleware → dependencies → route endpoint → services → DB/HTTP clients → response.
- Include background tasks, WebSockets, and mounted sub-apps when present.
