# \<ModuleName\> integration

<!-- kit:mamdouh-engineering-kit -->

Copy to `Documentation/Modules/<ModuleName>/INTEGRATION.md`.

## Coverage

Which facades/jobs/procedures were opened in this pass.

## Facades this module implements

| Interface | Class | Methods opened |
| --- | --- | --- |
| | | |

## Outbound calls

| Caller | File | Callee | Callee opened? |
| --- | --- | --- | --- |
| | | | |

## Inbound calls already traced

| Caller (other module) | Callee |
| --- | --- |
| | |

## If you change X (daily blast radius)

For Body-traced shared facades/jobs this module owns or calls, list who breaks if the signature or write behavior changes. Cite opened callers only.

| If you change… | Likely callers / dependents (opened) | Notes |
| --- | --- | --- |
| e.g. item balance facade / job | | |
| e.g. dealer balance job | | |
| e.g. posting entry | | |

## Jobs

| Job | What `Execute` does (if opened) |
| --- | --- |
| | |

## Procedures

| Procedure | Caller | Body opened? |
| --- | --- | --- |
| | | |

## Gaps

Relationships still unknown after search. Do not invent callers.

## Must not

- Full create/delete step lists (→ `WORKFLOWS.md`)
- Full screen catalogs (→ `API_AND_UI.md`)
