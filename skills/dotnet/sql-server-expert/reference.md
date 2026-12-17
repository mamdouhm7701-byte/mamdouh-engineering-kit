# Procedure review checks

## Parameter binding

- Dapper's default binds by name. A mismatch runs with the SQL default or NULL and does not throw.
- `AddWithValue` infers `nvarchar` and can widen a comparison. Prefer the helper the project already uses with an explicit type.
- `string` to `varchar` versus `nvarchar`: an implicit conversion makes the predicate unsargable. Match the column.
- Date: `datetime` rounds; `datetime2` matches a .NET `DateTime` more closely. Do not change the column type in a bug fix. Convert at the edge the code already converts at.
- Table-valued parameters: the column order of the `CREATE TYPE` is the contract. Do not reorder it.

## Predicates

- Leading wildcard `LIKE` cannot seek. Keep it only if the current search works that way.
- `OR` across tenant and optional filters often disables a seek. Look at how the existing search procedure applies optional filters before inventing a new pattern.
- Functions on the column (`YEAR(Date)`, `ISNULL(Col, 0) = @x`) block a seek. Compare against a range or a sentinel the way the current procedures do, if they do.

## Set-based writes

- A posting procedure should update the document status and insert the ledger rows in one set, the way its sibling procedure does.
- A cursor is a finding only if you were asked to change performance and a set-based rewrite preserves the row-by-row side effects. Some procedures call another procedure per line on purpose. Read those calls before removing the cursor.
- `UPDATE` without the tenant predicate is a cross-tenant write even when the id looks unique.

## Deploy

- Script changes as a new file in the folder the repository already uses for procedure scripts. Do not edit a migration that has been applied to production unless the team treats that folder as repeatable `CREATE OR ALTER` scripts. Check the folder's README or the neighboring files.
- `CREATE OR ALTER` keeps permissions. `DROP` then `CREATE` does not.
