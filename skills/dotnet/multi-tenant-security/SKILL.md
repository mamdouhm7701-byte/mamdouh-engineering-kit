---
name: multi-tenant-security
description: Checks tenant, branch, and authorization boundaries in multi-tenant ERP code. Use when a change reads or writes tenant data, accepts an id from the client, touches auth, jobs, cache, files, or offline storage. ObjectId is the ERP business key, not a MongoDB id. Does not add a tenancy model to an application that has none.
---

<!-- kit:mamdouh-engineering-kit -->

# Multi-tenant security

First decide whether this repository has tenancy. Search `TenantId`, `BranchId`, and the auth policy attributes. If none exist, say so and stop. Do not add them.

`ObjectId` is whatever the ERP uses it as (document id, permission object, or row key). Confirm from a table and a caller. Do not treat it as a MongoDB identifier.

The case list is in [reference.md](reference.md).

## Establish the source of truth

Find the one server-side place that resolves the tenant: claim, header parsed by middleware, or a database lookup on the user. That value is the one queries must use.

A `TenantId` on the DTO is safe only when existing actions ignore it and overwrite it from the accessor. If an action trusts the body, that is a finding.

## Check the path you are changing

For every new or edited read and write:

- EF: the global filter covers this entity, or the LINQ predicate includes the tenant. `IgnoreQueryFilters` is a finding unless the file is an explicit cross-tenant admin path that already exists.
- Dapper and stored procedures: the SQL text contains the tenant predicate. Filters on the client after a tenant-unscoped query are a finding.
- `BranchId`: match the null semantics of the neighboring query. Do not widen a branch user to all branches.
- Get-by-id: the id predicate and the tenant predicate are both present. An id guess from another tenant must return the same response as a missing id (the project's 404, not that tenant's row).
- Updates and deletes: the `WHERE` includes the tenant. Updating by id alone is a cross-tenant write when ids are not globally unique, and it is still an IDOR when they are.
- Cache keys, blob paths, SignalR groups, and hangfire or hosted-job arguments include the tenant. A job reconstructed from a queue must not run under the next request's tenant.
- Offline: the Dexie row is keyed or indexed by tenant, and logout clears it the way the app already clears auth data.

## Authorization

- Use the policy or filter the controller already uses. Do not add `[Authorize]` with no policy if the project uses named policies.
- Check the action that performs the write, not only the screen that shows the button.
- A branch permission is not a tenant permission. Read the existing handler before copying a tenant-only check onto a branch-scoped document.

## Output

```markdown
## Tenancy model
[where the tenant is resolved | not found]

## Path reviewed
- [operation]: [scoped? evidence path]

## Findings
- [severity] [file] [cross-tenant or missing auth scenario]

## Not checked
- [jobs, cache, offline, or other paths you did not open]
```

Do not "fix" a finding by logging the denial and still returning the row.
