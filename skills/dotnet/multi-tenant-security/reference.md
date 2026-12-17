# Tenant and authorization cases

Review the cases the change can reach.

## Identity

- User removed from a tenant but still holding a token. What does the request accessor return?
- User with access to tenant A sending an object id from tenant B.
- Branch user sending a document whose `BranchId` is null (tenant-wide) or belongs to another branch.
- Header or query `X-Tenant` overriding the claim. Accept it only if middleware already validates membership.
- Background job using a captured scoped service from the request that enqueued it.
- Integration or API key path. Find the client it impersonates and confirm the tenant is fixed to that client.

## Data access

- `Include` on a navigation that is not tenant-filtered when the parent is. The include can load another tenant's children if the relationship is by id only.
- Reporting SQL with a tenant filter on the fact table and none on the dimension.
- Bulk import that sets `TenantId` from the file.
- `ObjectId` used as a permission check without the tenant, so the same object id in another tenant grants access.
- Soft-deleted rows returned by a query that forgets `IsDeleted` while also forgetting the tenant. Fix the tenant filter first.
- Sequence or number series. A tenant must not consume or read another tenant's next number if series are partitioned. Check the procedure.

## Clients

- Vuex or Dexie retaining the previous tenant after switch-tenant.
- A list cached in memory or `sessionStorage` without the tenant in the key.
- Deep link with an id and no server check.
- Export and print endpoints. They are reads and need the same filter as the GET.

## Response discipline

- 404 for an object outside the tenant, matching the project's missing-object response.
- Do not return "belongs to another tenant."
- Validation errors must not echo another tenant's document number.
