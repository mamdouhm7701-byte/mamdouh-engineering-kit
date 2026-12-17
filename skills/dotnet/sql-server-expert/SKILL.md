---
name: sql-server-expert
description: Reviews and changes SQL Server stored procedures, indexes, and the Dapper or EF calls that use them. Use when editing SQL, query performance, parameters, transactions, or posting procedures. Preserves the procedure contract and tenant predicates.
paths:
  - "**/*.sql"
---

<!-- kit:mamdouh-engineering-kit -->

# SQL Server

Stored procedures in this ERP are a public contract. Read the procedure and the C# caller together. Parameter and plan checks are in [reference.md](reference.md).

## Before changing a procedure

1. Find every caller: Dapper `CommandType.StoredProcedure`, EF `ExecuteSql`, SQL Agent, and other procedures.
2. Record each parameter's name, type, length, precision, scale, default, and direction.
3. Record each result set's column order and names, and any output parameter or return code the caller reads.
4. Note whether the caller opens a transaction before the call.

## Edits that stay compatible

- Add a new parameter with a default, and have the new caller pass it. Old callers must still execute.
- Add a column at the end of a result set only if every reader uses names. If a reader uses ordinals, adding a column in the middle breaks it.
- Keep `SET NOCOUNT ON` if the procedure has it. Extra row-count messages break some Dapper and `ExecuteNonQuery` checks.
- Do not change a `decimal` to `float`, or shrink precision. Money stored as `decimal(18,4)` that becomes `decimal(18,2)` rounds the ledger.

## Tenant and branch

- The `WHERE` clause and every data-modifying statement include the tenant predicate used by the existing procedure family.
- A join to a lookup table that is tenant-owned also filters that table. A join without it returns another tenant's name on a matching id.
- Pass `@BranchId` the way callers already do. If null means "tenant-wide" in the current procedures, keep that. Do not turn null into the user's current branch inside SQL unless the current procedure already does.

## Transactions and errors

- If the application owns the transaction, the procedure must not `COMMIT` or `ROLLBACK` it. Use a savepoint only if existing procedures do.
- Match `XACT_ABORT` and `TRY/CATCH` to the neighboring procedure. Do not swallow an error the C# caller uses to roll back.
- `THROW` keeps the original error number better than `RAISERROR` of a new string, when the caller branches on the number. Check the caller.

## Performance

- Do not add an index, a hint, or `OPTION (RECOMPILE)` in a functional change.
- When the task is performance, get the actual plan or the procedure's reads from the user or from an existing diagnostic. Then change the statement that the plan shows.
- A parameter sniffed from a tenant with three rows can be the wrong plan for a tenant with millions. Confirm that before adding `RECOMPILE`.

## Do not

- Rewrite the procedure into LINQ as a drive-by.
- Use dynamic SQL for an `ORDER BY` that the current procedure handles with a fixed column list or a whitelisted `CASE`.
- Grant permissions or change ownership chaining.
