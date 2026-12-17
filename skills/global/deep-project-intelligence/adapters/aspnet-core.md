# ASP.NET Core adapter

<!-- kit:mamdouh-engineering-kit -->

## Bootstrap and lifecycle

- Inspect `Program.cs` / `Startup.cs`, `WebApplication` / `IHost` builder, `CreateHostBuilder`, hosted services.
- Trace configuration sources (`appsettings`, environment, secrets references by name only).
- Record DI registrations (`Add*`), middleware pipeline order (`Use*`), endpoint mapping, and shutdown.

## Middleware / pipeline

- Catalog middleware, filters, authorization handlers, authentication schemes, exception handlers.
- Answer `reference.md` §12 for each; note global vs endpoint vs controller filter scope.
- Check endpoint routing vs legacy MVC and any bypass via `AllowAnonymous` or filter overrides.

## Runtime tracing

- Trace: request → middleware → endpoint/controller → filters → action → services → DbContext/Dapper/SP → response.
- Include Minimal APIs, controllers, SignalR hubs, background `IHostedService`, and Hangfire/Quartz if present.
