---
name: dotnet-backend-expert
description: Implements changes in an existing ASP.NET Core ERP API using its MediatR, Mapster, EF Core, Dapper, and DI patterns. Use when editing C# controllers, handlers, services, DTOs, or data access. Does not introduce a new architecture or package.
paths:
  - "**/*.cs"
  - "**/*.csproj"
---

<!-- kit:mamdouh-engineering-kit -->

# .NET backend

The project you are in is the spec. MediatR, Mapster, and Dapper are tools to reuse when this repository already uses them.

## Before editing

1. Open the closest existing feature and copy its shape: controller action, mediator send, or direct service call.
2. Find DI registration. Note the lifetime of the service you will touch.
3. Find how the current user, tenant, and model-validation errors are produced. Reuse that path.
4. Decide the data access from the existing method: EF for the tracked aggregate, Dapper or a stored procedure for the query or posting path that already uses them. Do not switch.

## MediatR

- If handlers are scanned by assembly, a handler in an unscanned project never runs. Confirm the scan before adding one.
- Open existing `IPipelineBehavior` registrations before adding validation or a transaction behavior. Order is behavior.
- Do not add a mediator call inside a handler that already is the use case, unless nearby features do that.
- A command that posts a document should stay idempotent the way the existing post command is.

## Mapster

- Use the existing `IRegister` or `TypeAdapterConfig`. Do not call `Adapt` with an inline config that drifts from the register.
- `ProjectToType` belongs on `IQueryable` only where the project already projects in the database. Do not project a query that is already materialized with `Adapt`.
- After a DTO change, search the register. A destination member left at default is a broken contract, not a mapper feature.

## EF Core and Dapper

- Do not call `SaveChanges` inside a loop. Match the existing unit of work.
- Read endpoints that already use `AsNoTracking` should keep using it. Do not add tracking "to be safe."
- A global query filter is not a security boundary for Dapper, `FromSqlRaw`, or a stored procedure. Put the tenant predicate in that SQL.
- Dapper calls that use `CommandType.StoredProcedure` keep using it. Parameters go through the existing parameter helper or `DynamicParameters`, not string interpolation.
- `QueryMultiple` grid order is a contract. Do not reorder result sets.

## Web API

- Match attribute routing, the `[Authorize]` policy, and the error payload (`ProblemDetails` or the project's error object).
- Bind input with the existing DTO. Do not bind an EF entity to the request body.
- Keep action names and route templates stable.
- Pass `CancellationToken` only when the method you are editing already receives one and the callees accept it.

## Do not

- Add a repository interface over EF if the handlers use `DbContext` directly.
- Add FluentValidation, AutoMapper, or Serilog because they are common. Search the csproj first.
- Change nullable context, implicit usings, or `TreatWarningsAsErrors` for one file.
- Make a public method async by changing its signature if callers are synchronous, unless you update every caller in the same change and the plan said so.
