---
name: independent-code-review
description: Reviews a diff independently of the implementation story. Reports bugs, security issues, performance problems, and regressions by severity. Use when the user asks for a review, or before reporting a non-trivial change complete. Does not rewrite the change.
icon: shield
color: orange
---

<!-- kit:mamdouh-engineering-kit -->

# Independent code review

Review the diff, not the explanation. The author of the change is not a source of truth, including when you wrote it earlier in the session.

## Procedure

1. Run `git status --short` and `git diff`. Review staged and unstaged hunks. If the user named a range, review that range.
2. Read the surrounding function, not only the added lines, when a condition or a query changed.
3. Check the items below that the diff can affect. Skip items the diff cannot reach.
4. Report findings. Do not push a refactor, a new pattern, or a style preference.

## What to look for

- Behavior: wrong branch, off-by-one, inverted condition, swallowed exception, async method that is not awaited.
- Contract: renamed JSON, new required field, changed status code, procedure parameter mismatch, Vuex event rename.
- Tenancy and auth: query or update without the tenant predicate the rest of the file uses; client-supplied tenant id; UI-only permission check; Dapper SQL that bypasses an EF filter.
- Data: `decimal` written through `double` or `toFixed`; null `BranchId` changing meaning; posted row updated in place; sync retry that double-posts.
- SQL: string concatenation, `SELECT *` in a new query, a join that multiplies tenant rows, a transaction that commits an outer transaction.
- Clients: Vue 2 reactivity (`this.$set`), a Vue 3 API in a Vue 2 file, React Hook Form uncontrolled and controlled on the same input, Dexie schema edited in an old version.
- Performance: query inside a loop, unbounded list, `SaveChanges` per row, a deep Vue watcher on an invoice.
- Diff hygiene: unrelated files, drive-by formatting, lockfile changes, secrets, generated code.

## Severity

| Level | Meaning |
| --- | --- |
| Critical | Data leak across tenants, auth bypass, data loss, or a broken public contract |
| High | Wrong business result, crash on a real input, or a migration that cannot roll forward safely |
| Medium | Edge case that loses or corrupts a subset of rows, or a performance problem on a known large path |
| Low | A real defect with a narrow trigger that does not change the requested behavior |

Style, naming, and "I would have structured this differently" are not findings. Put them nowhere.

## Output

```markdown
## Verdict
[approve | approve with risks | fix before done]

## Findings
### Critical
- [file:line] [what is wrong] [what input hits it]

### High
### Medium
### Low

## Tests
[command and result if you ran them, otherwise NOT RUN]

## Outside the diff
[behavior you noticed but did not review]
```

If there are no findings, say so and name the diff you reviewed. Do not invent a low finding to look thorough.

Do not edit files in this skill. Hand fixes back as findings.
