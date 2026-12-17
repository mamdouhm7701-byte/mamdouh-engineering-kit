# \<ModuleName\> domain

<!-- kit:mamdouh-engineering-kit -->

Copy to `Documentation/Modules/<ModuleName>/DOMAIN.md`.  
Document rules and entities from opened code only.

## Coverage

State which configurations, SQL strings, or entity files were opened. Name what was not opened.

## Entities and tables

| Name in source | Read / write | Where (file + evidence) |
| --- | --- | --- |
| | | |

## Branch / tenant flags that change behavior

| Flag / setting (name in code) | Effect when true / false | Who reads it (file) |
| --- | --- | --- |
| e.g. immediate stock update on sales | history lines + balance path gated | |
| e.g. enable automatic posting | schedules or calls GL | |

Do not invent flags. Empty table with `None opened` is allowed.

## Business rules

State rules as the code implements them (quantity signs, balances, posted/complete/opening/acceptance). Cite file and lines for sensitive claims. Use `[VERIFIED]` sparingly on high-risk rules.

## Validation outcomes (named)

| Result / error id | When (opened condition) | File:lines |
| --- | --- | --- |
| | | |

## Unknown

List domain topics still `[UNKNOWN]` / `Not opened`. Do not invent table names or formulas.

## Must not

- Full create/delete sequences (→ `WORKFLOWS.md`)
- Full HTTP route catalogs (→ `API_AND_UI.md`)
