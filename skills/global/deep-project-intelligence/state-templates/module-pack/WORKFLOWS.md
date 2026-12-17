# \<ModuleName\> workflows

<!-- kit:mamdouh-engineering-kit -->

Copy to `Documentation/Modules/<ModuleName>/WORKFLOWS.md`.  
This is the home for operation steps. A reader must understand an operation from this file alone.

## Coverage

**Body-traced:** `path` + symbol + line range for every method whose body was opened.  
**Call-site only:** invocations seen whose callee body was **not** opened — list symbol; do not narrate its writes.  
**Not opened:** named files/types/methods that exist but were not opened.

## Document-type cards (daily trust bar)

One card per stock/dealer document type that reached `investigated` (or an honest `Not opened` row). Put the card **above** the long numbered steps so a developer sees create/delete effects first.

### Card: \<TypeName, e.g. Sales invoice\>

| | Create | Delete / void | Edit (if opened) |
| --- | --- | --- | --- |
| Entry (UI → API → command) | | | |
| ItemStores / stock | in-request / job / no-op / Not opened | (cite **delete** override) | |
| Dealer balance | in-request / job / no-op / Not opened | | |
| GL / posting | in-request / job / none / Not opened | posted guard? | |
| Branch flags that change behavior | | | |
| Named errors (opened) | | | |
| Body-traced citations | `path:symbol:lines` | | |

Call-site-only jobs stay “schedules X” until `Execute` is Body-traced.

## \<Operation name, e.g. Document create\>

Entry: screen/API → command/handler (paths + permissions).

Numbered steps from **Body-traced** code only (cite lines). If reading stopped mid-method, write “body after line N not opened” and stop inventing steps:

1. …
2. …

### Effect contract (must match the card above)

| Effect | Create (this type) | Delete/void (this type) |
| --- | --- | --- |
| ItemStores / stock | in-request / schedules job / no-op override / Not opened (+ flag + sign if opened) | same four-way; cite **delete** override |
| Dealer balance | in-request / schedules job / no-op / Not opened | same; say if delete still schedules dealer job |
| GL / posting | in-request / job / none on path / Not opened | posted guard; unpost/clear journal? |
| Other (serials, source consumed qty, …) | … | … |

Error / rollback notes — **named** result/error identifiers; discarded `Result` checks; try/catch that still returns success after save when present.  
When a balance/stock validator is Body-traced: list **every opened branch in source order** (do not collapse to one outcome). Say whether the caller checks or discards the result (cite line).  
Document-type overrides: open the override; do not assume the base virtual.  
Sibling families not traced stay in Coverage — do not imply the standard path applies. Do not add POS/restaurant/returns prose in this module until the standard sales create+delete §21.12 checklist is complete.

```text
UI -> API -> Handler -> … -> DB / Job
```

## \<Operation name, e.g. Document delete\>

Same structure. State posted checks, balance restore, and dealer updates **from this path only**.

## Other related operations

Name files that exist but were not opened. Do not describe them as if traced.

## Must not

- Replace steps with “see OP-…” or “see execution-traces”
- Invent steps for unopened methods
- Ship an `investigated` stock/dealer type without a Document-type card + Effect contract
- Re-copy full domain table catalogs (→ `DOMAIN.md`)
