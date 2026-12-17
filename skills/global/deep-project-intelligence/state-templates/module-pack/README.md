# \<ModuleName\>

<!-- kit:mamdouh-engineering-kit -->

Copy to `Documentation/Modules/<ModuleName>/README.md` and fill from opened code.  
Do not leave headings empty — use `Not opened in this pass` when needed.  
This file is a quick entry point, not a pointer to `docs/deep-analysis/`.

## Coverage

| Item | Status |
| --- | --- |
| Controllers / entry points | Count or list; say which action bodies were opened |
| Body-traced | `path` + symbol + line range |
| Call-site only | Invocation seen; callee body not opened |
| Not opened | Named types/files still unopened |

## Responsibility

Write what opened handlers actually do (one or two short paragraphs). Name the main create/delete (or equivalent) path.

## Registration

List facade bindings, jobs, and registrar method/file when present. Say when none exist.

## See also (inside this folder)

- Domain rules → `DOMAIN.md`
- Routes and screens → `API_AND_UI.md`
- Operation steps → `WORKFLOWS.md` §…
- Cross-module calls → `INTEGRATION.md`

Optional: `Deeper investigation: docs/deep-analysis/execution-traces.md#…`

## Must not

- Full numbered workflow steps (those belong in `WORKFLOWS.md`)
- Full API tables (those belong in `API_AND_UI.md`)
- “See OP-…” as a substitute for Responsibility
