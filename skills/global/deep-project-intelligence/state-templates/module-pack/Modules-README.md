# Module knowledge base

<!-- kit:mamdouh-engineering-kit -->

Copy to `Documentation/Modules/README.md`.  
This folder is the engineering detail behind `Documentation/BUSINESS_MODULES.md`.  
Each module folder records what was opened. It is not a claim that the module was fully analyzed.

## Modules and status

| Module | Project path | Folder | Status |
| --- | --- | --- | --- |
| | | `Documentation/Modules/<Name>/` | Written / partial — see that folder’s Coverage |

## Document-type index (do not generalize across rows)

List every major document / operation family found in evidence. Status is per type — a Body-traced sales create does **not** describe POS/return/restaurant.

| Module | Document / family type | Create | Delete | Edit | Effect card? | Link |
| --- | --- | --- | --- | --- | --- | --- |
| Sales | Standard sales | Body-traced / Not opened | … | … | yes/no | `Sales/WORKFLOWS.md#card-…` |
| Sales | POS / restaurant / return / … | | | | | |
| Purchase | Purchase / return / order | | | | | |
| Inventory | Stocktaking / damage / … | | | | | |

## Files in a module folder

`README.md`, `DOMAIN.md`, `API_AND_UI.md`, `WORKFLOWS.md`, `INTEGRATION.md` — see [module-pack templates](./) and `reference.md` §21.9.

Satellites that are not business modules get no folder here unless evidence justifies one.
