# Spring adapter

<!-- kit:mamdouh-engineering-kit -->

## Bootstrap and lifecycle

- Inspect `@SpringBootApplication`, application context, bean lifecycle, `ApplicationRunner`/`CommandLineRunner`.
- Trace configuration properties and profile-specific config (secret values never copied).

## Middleware / pipeline

- Catalog filters, interceptors, `HandlerInterceptor`, security filter chain, advice; answer `reference.md` §12.
- Record filter order and security matcher scopes.

## Runtime tracing

- Trace: request → filters → DispatcherServlet → interceptors → controller → services → repositories → DB → response.
- Include messaging listeners, scheduled methods, and WebFlux handlers when present.
