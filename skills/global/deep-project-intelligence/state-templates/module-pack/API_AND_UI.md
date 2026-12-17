# \<ModuleName\> API and screens

<!-- kit:mamdouh-engineering-kit -->

Copy to `Documentation/Modules/<ModuleName>/API_AND_UI.md`.

## Coverage

Say which controller actions and Vue URL searches were done. Handler behavior for traced ops lives in `WORKFLOWS.md`.

## Primary operations

For every investigated path that has a UI, fill **all** of: Vue file/route, permission name, controller action. Route string alone fails the screen-map rule (§21.5 item 27). Naming a `.vue` file without the route/POST path also fails.

| HTTP | Route | Controller action | Permission | Vue file + route | Behavior |
| --- | --- | --- | --- | --- | --- |
| | | | | | → `WORKFLOWS.md` §… |

## Read / copy / settings / lookup routes

List routes discovered under this module (copy, opening/closing, migration, bulk post, lookups, logo, reference-number, tokens, …). Handler Body-traced **or** `Not opened` — discovery rows are required when attributes exist.

| HTTP | Route | Controller | Vue (if found) | Status |
| --- | --- | --- | --- | --- |
| | | | | Body-traced / Not opened |

## Other routes (listed, handlers not opened)

| Route attribute / path | Controller | Notes |
| --- | --- | --- |
| | | Not opened |

## Must not

- Stock / posting / balance step narratives (→ `WORKFLOWS.md`)
- Inventing permissions or screens without evidence — use `screen not found` / `[UNKNOWN]`
- Shipping a module pack with only login or capabilities while admin/stream/other families exist in evidence without `Not opened` rows
