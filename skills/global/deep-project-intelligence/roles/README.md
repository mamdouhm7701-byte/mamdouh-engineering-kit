# Deep Project Intelligence Roles

<!-- kit:mamdouh-engineering-kit -->

Role briefs for supervised Project Intelligence investigations live in this folder.

| Brief | Status |
| --- | --- |
| [verification.md](verification.md) | **I2 shipped** — independent claim verification |
| architecture, frontend, backend, business_rules, database, integration, jobs, failure | I3+ |

Do **not** add parallel PI investigator agents under kit `agents/` unless a future requirement justifies it.

Verification isolation: fresh Task/subagent, path allowlists, no benchmark expected answers, no investigator transcript. Isolation is best-effort — see the v2 design §9 limitations and [verification.md](verification.md).
