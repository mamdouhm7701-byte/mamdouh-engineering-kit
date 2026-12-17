---
name: nestjs-backend-architect
description: Implements changes in an existing NestJS API using its modules, guards, DTO validation, and Prisma or PostgreSQL access. Use when editing Nest controllers, providers, or Prisma schema. Does not add a second ORM, a new package, or a parallel module layout.
---

<!-- kit:mamdouh-engineering-kit -->

# NestJS backend

Confirm the repository is NestJS (`@nestjs/core` in `package.json`). If it is not, stop and use the stack that is actually here.

## Before editing

1. Open the module that owns the area. List its controllers and providers.
2. Open one controller method and note the guard, the DTO pipe, and how errors are thrown (`HttpException`, a filter, or a domain exception).
3. Open Prisma schema if `schema.prisma` exists. If data access is raw `pg` or Knex instead, stay with that.
4. Find where the authenticated user and, if present, the tenant are attached to the request.

## Module shape

- Register a new provider in the module that will inject it. Export it only if another module already imports this module for the same reason.
- Do not mark a provider `@Global()` for one consumer.
- Inject the existing `PrismaService`. Do not instantiate `new PrismaClient()` inside a provider.
- Circular imports are a sign you put the class in the wrong module. Move it to the module that already both sides import, if one exists. Do not add `forwardRef` as the first move unless the codebase already uses it for this pair.

## HTTP and validation

- DTO classes follow the validation library already configured (`class-validator` and the global pipe, or Zod, or none). Do not add a library.
- A property missing from the DTO is not accepted when the global pipe uses whitelist. Add the field to the DTO if the client must send it.
- Keep route paths and HTTP statuses. Match the existing prefix (`api`) rather than hardcoding a second one.
- Authorization uses the existing guard or `@Roles` / policy decorator. A check inside the service does not replace the guard the other routes use, and a guard does not replace a tenant predicate in the query.

## Prisma and PostgreSQL

- Schema changes are a new folder under `prisma/migrations`. Do not edit a migration that is already applied.
- Queries select what the handler returns. Do not `include` a relation the response does not use if the neighboring method is selective.
- Writes that must commit together use `prisma.$transaction` with the interactive or sequential form the project already uses.
- Raw SQL uses `Prisma.sql` tagged templates. `$queryRawUnsafe` with string concatenation of request input is a defect.
- A tenant column in the schema is a filter in the query, not only a field on the create data.

## Do not

- Introduce Nest CQRS, a generic repository, or a new logger unless the project already has it.
- Change `strict` TypeScript settings or `any` policy in `tsconfig` for one DTO.
- Generate the entire Prisma client as a formatted diff. Generate only if the schema changed and the project expects the generated client to be committed. Check whether `node_modules/.prisma` is the only output. Do not commit `node_modules`.
