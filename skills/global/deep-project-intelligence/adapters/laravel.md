# Laravel adapter

<!-- kit:mamdouh-engineering-kit -->

## Bootstrap and lifecycle

- Inspect `bootstrap/app.php`, service providers, `Kernel` (HTTP/Console), route service provider.
- Trace container bindings, config, and boot/register methods.

## Middleware / pipeline

- Catalog HTTP middleware groups/aliases, route middleware, policies, observers; answer `reference.md` §12.
- Record global vs group vs route attachment; note middleware priority.

## Runtime tracing

- Trace: request → middleware → route → controller/action → form requests → services/models → Eloquent/query → response.
- Include jobs, events/listeners, notifications, artisan commands, and scheduled tasks when present.
