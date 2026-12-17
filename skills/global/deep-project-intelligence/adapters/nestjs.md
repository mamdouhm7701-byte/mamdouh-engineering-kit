# NestJS adapter

<!-- kit:mamdouh-engineering-kit -->

## Bootstrap and lifecycle

- Inspect `main.ts`, `NestFactory`, module imports, global pipes/filters/guards/interceptors.
- Trace providers, dynamic modules, and lifecycle hooks (`onModuleInit`, `onApplicationShutdown`).

## Middleware / pipeline

- Catalog middleware, guards, interceptors, pipes, exception filters; answer `reference.md` §12.
- Distinguish `APP_*` global providers vs controller/method decorators.
- Note short-circuit via guards and transformed requests via pipes.

## Runtime tracing

- Trace: request → middleware → guards → interceptors → pipes → controller → providers → ORM/Prisma/HTTP → interceptor → response.
- Include microservices transporters, queues, cron, and GraphQL resolvers when present.
