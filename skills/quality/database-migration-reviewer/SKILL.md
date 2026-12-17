---
name: database-migration-reviewer
description: Reviews SQL Server, EF Core, and Prisma database changes for compatibility, data loss, tenant safety, and deploy order. Use when a change adds or edits a migration, stored procedure, table, column, or index. Does not apply destructive changes unless they were explicitly requested.
paths:
  - "**/*.sql"
  - "**/Migrations/**"
  - "**/prisma/migrations/**"
---

<!-- kit:mamdouh-engineering-kit -->

# Database migration review

A schema change ships in the order that keeps the current application running. The current application includes the build that is still in production during the deploy.

## Identify the mechanism

Open the folder the team already uses. Do not introduce a second one.

| What you find | How changes ship |
| --- | --- |
| `prisma/migrations` | A new migration directory. Never edit one that has been applied |
| EF `Migrations/` plus a snapshot | A new migration. Do not hand-edit the snapshot without `dotnet ef` unless the repo's migrations are hand-written and the snapshot is absent |
| Repeatable `CREATE OR ALTER PROCEDURE` scripts | Procedure body changes without a table drop. Note that this is not a versioned migration |
| One-off SQL scripts | A new script. Do not change a script the history shows as already run |

If you cannot tell whether a script is repeatable or already applied, say that and do not modify old scripts.

## Expand, then contract

Compatible order:

1. Add a nullable column or a new table.
2. Deploy code that writes both the old and the new shape, or only the new shape if the old code does not read it.
3. Backfill in batches that include the tenant predicate.
4. Make the column required only after the backfill.
5. Drop the old column only after no deployed code reads it. That drop is a later change unless the user asked for it in this release and confirmed nothing reads it.

In one release, do not rename a column, change a type, or drop a procedure the current Dapper call still uses.

## Review the script

- `UPDATE` and `DELETE` include the tenant predicate when the table has `TenantId`. A backfill without it rewrites every tenant. That can be correct for a global backfill; call it out and require an explicit `WHERE` the author can defend.
- `NOT NULL` on a new column without a default fails on existing rows. Add the default or a backfill first.
- Decimal precision must hold the values the C# type sends. Shrinking scale is data loss.
- An index creation on a large table can lock. If the repo uses online index builds, follow that syntax. Do not invent `ONLINE = ON` if the edition or the existing scripts do not use it.
- A Prisma migration that drops a column shows as data loss in the SQL. Treat it as a contract break.
- Seed data that inserts fixed ids must be idempotent the way existing seeds are, and must not copy one tenant's rows into another.

## Output

```markdown
## Mechanism
[EF | Prisma | repeatable procedure | one-off script]

## Change
[what the script does]

## Deploy order
1. [database step]
2. [application step]

## Data loss
[none | what is destroyed]

## Tenant scope
[predicate, or not applicable]

## Rollback
[possible | forward-fix only, and why]
```

Do not run the migration against a database unless the user pointed you at a specific non-production database and asked you to apply it. Reviewing the script is the default.
