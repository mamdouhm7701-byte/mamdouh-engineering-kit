---
name: api-contract-validator
description: Compares an API's implemented contract with its DTO, serializer settings, stored procedure, and existing clients. Use before changing an endpoint, request, response, status code, or procedure result. Flags breaking changes instead of assuming the contract.
---

<!-- kit:mamdouh-engineering-kit -->

# API contract validator

The contract is the code that runs, plus one real caller. A DTO file alone is not the contract until you see how it is serialized and who reads it.

## Collect the contract

For the endpoint being changed, open:

1. The controller action or minimal-API delegate: verb, route, auth policy, status codes.
2. The request and response types, including properties inherited from a base DTO.
3. Serializer settings: Newtonsoft or System.Text.Json, camelCase, null omission, enum as string or number, date format.
4. Mapster or manual projection that fills the response. A property missing from the map is not in the contract, even if it is on the class.
5. One caller in Vue, React, Flutter, or another API. Note the property names it reads.
6. The stored procedure result, if the action returns it. Column names and the Dapper type must match, including `[Column]` or custom map attributes if present.

## Breaking changes

Treat these as breaking unless the user explicitly requested a new version or a coordinated client change:

- Remove, rename, or retype a JSON property a caller reads
- Add a required request field, or stop accepting a field a caller sends
- Change a route, verb, or route parameter name
- Change a success status (200 versus 201) or the error body shape
- Change an enum from number to string, or reorder a result set consumed by ordinal
- Make a previously nullable response field non-null in a way that changes meaning, or the reverse for a field the client renders directly
- Change paging property names (`items` versus `data`, `totalCount` versus `total`)

Adding an optional response field is compatible if existing clients ignore unknown JSON. Say that, and still name the field.

## Procedure when asked to change the contract

1. Write the before and after shape as JSON with example values, using the real casing.
2. List callers you found and callers you did not search.
3. Keep the old property populated until the user approves its removal, if an old client is in the repo.
4. Do not bump a version prefix (`/api/v2`) unless the project already versions that way and the user asked.

## Output

```markdown
## Endpoint
[verb] [route] — [auth]

## Serializer
[library, casing, nulls, enums]

## Response that callers see
[fields actually assigned]

## Callers
- [path]: [fields used]

## Breaks
- [change]: [who it breaks]

## Compatible
- [change]: [why]
```

If you cannot find a caller, say the search you ran and do not call the change safe.
