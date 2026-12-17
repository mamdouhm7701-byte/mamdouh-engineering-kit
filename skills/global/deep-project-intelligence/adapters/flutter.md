# Flutter adapter

<!-- kit:mamdouh-engineering-kit -->

## Bootstrap and lifecycle

- Inspect `main.dart`, `runApp`, binding initialization, dependency injection setup, environment/flavor entry points.
- Trace navigation bootstrap and first route.

## Middleware / pipeline

- Catalog navigation observers, route guards, interceptors on HTTP clients, platform channel wrappers; answer `reference.md` §12 adapted to client-side pipeline language.
- Note auth gates on routes/widgets and bypasses.

## Runtime tracing

- Trace: user action → widget/bloc/cubit/provider → API client → backend contract → UI state update.
- Include isolates, background services, and platform channels when present.
