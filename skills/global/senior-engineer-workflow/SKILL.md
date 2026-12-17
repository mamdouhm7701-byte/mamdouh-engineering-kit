---
name: senior-engineer-workflow
description: Runs analyze, plan, execute, verify, and report for a non-trivial code change. Use when implementing a feature, fixing a bug, changing an API or business rule, or touching more than one file. Decides for maintainability and the existing business requirement, and names risks before editing.
icon: rocket
color: blue
---

<!-- kit:mamdouh-engineering-kit -->

# Senior engineer workflow

Use this for any non-trivial change. A one-line comment or typo does not need the full plan; say that and edit the line.

Maintainability here means the next change can follow the same files. It does not mean more abstractions.

## 1. Analyze

Follow `codebase-intelligence` if the flow is not already in this conversation.

Write:

- The request, one sentence
- The execution path, with file paths
- The business rule as implemented, if behavior is involved
- The components, endpoints, and database objects in that path

## 2. Plan

Do this before the first edit. Include:

- Root cause, or the implementation approach
- Files expected to change
- Risks and edge cases (tenant filter, rounding, null branch, older offline rows, existing callers)
- The smallest change that satisfies the request

Stop and ask before you:

- Add or upgrade a dependency
- Change a public route, DTO, procedure parameter, or required field
- Change a table, index, or procedure contract
- Refactor code outside the failing path

If the user already approved the approach in the same conversation, do not ask again. Proceed.

## 3. Execute

- Edit only the files in the plan. If you discover another required file, add it to the plan in one line and then edit it.
- Reuse the existing service, Vue component, helper, or procedure.
- Keep the local error handling, logging, and naming.
- Follow `engineering-practice`. Clean Code and SOLID use the control flow and types already in the file.
- Do not add a new interface for one implementation.

## 4. Verify

- Run the smallest existing test that covers the behavior, or the project build if no test exists.
- Re-read the public contract you touched.
- Re-read the SQL or Prisma query for tenant predicates and parameter types.
- Run `git diff` and revert hunks that are not required for the request.

## 5. Report

Use `/engineering-report` structure:

- What changed
- Why it changed
- Files modified
- Tests executed and their actual results
- Remaining risks
- Manual steps

A result you did not run is `NOT RUN`.

## Decision rules

| Situation | Decision |
| --- | --- |
| Two fixes work | Choose the smaller diff that matches the local pattern |
| UI and database both implement the rule | Change the owner that already persists it, and note the other |
| The clean design needs a new project | Reject it and patch the existing project |
| A nearby smell is real but unrelated | Mention it under remaining risks. Do not fix it |

## Worked shape

Request: "Header discount is applied on the tax-inclusive total."

Analyze finds `SalesInvoiceCalculator.ApplyHeaderDiscount` runs after `TaxCalculator.Apply`, and `dbo.PostSalesInvoice` repeats that order. Plan: change the order in both places, leave line discounts alone, no DTO change. Verify: the existing invoice test plus a read of the procedure. Report names both files and the command that was run.
