# Amany Methodology Adoption — DPI Workflow Design

<!-- kit:mamdouh-engineering-kit -->

**Status:** DESIGN ONLY — awaiting approval before any implementation  
**Date:** 2026-12-08  
**Source methodology:** `/Users/moelshaer/Desktop/Cursor_Project_Intelligence_Prompt.pdf` (“Ultimate Cursor Project Intelligence Prompt”)  
**Baseline:** Existing DPI Phases 0–11 (`skills/global/deep-project-intelligence/SKILL.md`), `reference.md`, adapters, `inventory.py`; I1/I2 `project_state.py` (unchanged contracts); v2 modes in [`project-intelligence-v2-design.md`](project-intelligence-v2-design.md); prior audit [`amany-methodology-vs-kit-audit.md`](amany-methodology-vs-kit-audit.md).

**Non-goals for this document:** No source edits, no I1/I2 changes, no I3–I8 implementation, no new agents/skills, no runtime behavior change until a later approved implementation plan.

---

## 1. Amany methodology — extracted investigation principles

These principles are **extracted**, not invented. Each cites the PDF phase that mandates it.

| ID | Principle | PDF source |
| --- | --- | --- |
| P1 | **Single continuous investigation** under one Principal-Architect role; stages are sequential sections of one mission, not isolated documentation jobs | Role + How to use; Phases 1–11 as one prompt |
| P2 | **Inspect implementation, not filenames**; never assume from folder names | Phase 1 |
| P3 | **Follow execution paths** UI → API → business logic → database **and back**; identify module dependencies | Phase 1 |
| P4 | **Business domain before exhaustive cosmetics** — product problem, users, entities, workflows, rules, roles, tenant/branch, lifecycles, financial/transactional rules | Phase 2 |
| P5 | **Architecture as lived lifecycle** — request lifecycle, authn/authz lifecycle, DI, transactions, errors, concurrency | Phase 3 |
| P6 | **Database intelligence with call-path tracing** for important ops: UI → API → Service → Repository → SQL/SP → Result → UI; distinguish verified vs inferred when live DB absent | Phase 4 |
| P7 | **Business operations are first-class** — E2E workflows with entry, UI, API, backend, validations, DB, transactions, response, **errors**, **side effects**, related modules; Mermaid when useful | Phase 5 |
| P8 | **Prioritize critical workflows over minor utilities** | Phase 5 |
| P9 | Conventions and MUST/MUST-NOT from **this** codebase only | Phase 6 |
| P10 | **High-risk focus** — financial calculations, transactions, auth, multi-tenancy, deletion, **inventory and balances**, integrations, offline, compatibility | Phase 7 |
| P11 | Persistent knowledge for future sessions (docs + concise rules referencing deep docs) | Phases 8–10 |
| P12 | **Verification before done** — re-check vs code; evidence labels VERIFIED / INFERRED / UNKNOWN / NEEDS INVESTIGATION; no fabrication | Phase 11 + Strict rules |
| P13 | **Read-only** on application source, DB schema, packages, env | Strict operating rules 1–5 |
| P14 | Large repos: incremental passes + **explicit discovery checklist**; never claim complete understanding while important areas remain unexplored | Phase 1 + How to use |

**Kit adaptation note (not a new methodology):** DPI already stores analysis under `docs/deep-analysis/` and optional `docs/unified/`, and PI under `docs/project-context/`. Amany Phase 8’s file names map to those existing trees (see §3). Optional `.cursor/rules` generation remains **out of default DPI** (preserve PI/DPI separation; rules stay project-owned).

---

## 2. Mapping: Amany requirements → current Kit capabilities

| Amany requirement | Existing Kit artifact | Fit today | Adoption action (design) |
| --- | --- | --- | --- |
| Systematic discovery + checklist | `inventory.py`, `.checkpoint.json`, `file-analysis-registry.md` | **Strong (code)** | Keep as Phase A foundation |
| Explore FE/BE/DB/jobs/integrations | DPI Phase 0–1 + adapters | **Partial** | Keep inventory; feed **operation candidate list** early |
| Business domain | DPI Phase 7; PI `business-domains.md` stubs | **Late / weak priority** | **Advance** domain+operation selection before mass file analysis |
| Architecture + auth lifecycle | DPI Phases 2–3; `middleware-registry.md` §12 | **Present, fragmented** | Run as **context for operations**, not a disconnected doc sprint |
| DB intelligence + path formula | DPI Phase 6; `database-analysis.md` | **Present, often after file grind** | Bind DB work to **active operation traces** |
| E2E workflow mapping + side effects | DPI Phase 5; `execution-traces.md` §3.4/§13; business-to-code §14 | **Template exists; not operation-first** | Make **Operation Investigation Loop** the core; traces become primary work product |
| Prioritize critical over utilities | v2 `critical_path` mode (design); DPI default is `full` file gate | **Designed, not default DPI behavior** | Adopt Amany priority inside **`operation_first` / reinforced `critical_path`** workflow; keep `full` compatible |
| Risk: inventory/balances/auth/finance | DPI Phase 8; rules/skills outside DPI | **Mentioned** | Embed Phase-7 risk checklist into every operation completion predicate |
| Evidence labels | `reference.md` §10; PI/DPI | **Aligned** | Unchanged vocabulary; also store as I1 claims |
| Verification | DPI Phase 11 auditor; I2 `record-verification` / packs | **Split** | Phase 11 stays; I2 VER for operation claims without changing I2 rules |
| Continuous context | Single PDF session vs multi-phase Markdown handoff | **Gap** | `operation-backlog.md` + I1 claims as durable session memory |
| Claim/evidence integrity | I1/I2 `project_state.py` | **Strong (code)** | Integrate as integrity layer **during** investigation |
| Freshness | I2 `check-freshness` | **Strong (code)** | After traces/claims for an operation; unchanged semantics |
| Supervised queue | I3 (not built) | **Missing** | Design uses `unresolved-investigation-register.md` only; no I3 |

---

## 3. Proposed revised investigation workflow

### 3.1 Modes (compatibility)

| Mode | Behavior | Default |
| --- | --- | --- |
| `full` | **Unchanged** today’s DPI Phases 0–11 and Phase 10 file gate | Remains default when no mode flag (compatibility) |
| `operation_first` (**new instruction mode**, maps to Amany) | Reordered workflow below; Phase 10 unified docs may be partial; **operation completion** gates proof report | Opt-in / recommended for unfamiliar ERP understanding |
| `critical_path` (v2 design) | Aligns with `operation_first` once user confirms operation/file set | Existing design; procedure reused |
| `incremental` | Fingerprint/claim-driven refresh (v2); uses I2 freshness | Unchanged design |

**PI (`/project-intelligence`)** remains unchanged: `discover.py` + `docs/project-context/`.

### 3.2 `operation_first` spine (Amany order, DPI artifacts)

One continuous agent session (or resume via backlog). Do **not** treat each letter as a separate chat product.

```text
A  Inventory + optional project_state init          [DPI 0 + inventory.py + optional I1 init]
B  Classify stack + adapters + light domain scan     [DPI 1 partial]
C  Bootstrap/auth pipeline skim (lifecycle only)     [DPI 3 partial — enough to trace ops]
D  Select critical BUSINESS OPERATIONS (P4,P7,P8,P10)
     → user confirm if critical_path/operation_first
E  OPERATION INVESTIGATION LOOP (repeat)             [Amany 1+4+5+7 fused]
     for each operation O:
       E1 Frontend entry + user action
       E2 API + middleware/auth on path
       E3 Controllers/handlers → services/facades/repos
       E4 DB tables/SPs/triggers + transaction boundary
       E5 Jobs/queues/Hangfire/scheduled side effects
       E6 Integrations
       E7 Inventory/accounting/balance side effects
       E8 Error/retry/rollback/recovery
       E9 Write/update execution-traces + business-to-code
       E10 Emit I1 claims/evidence/deps (optional but recommended)
       E11 I2 check-freshness on touched paths; queue VER for high-risk claims
F  Architecture consolidation from completed ops     [DPI 2 remainder]
G  Broader DB catalog for in-scope artifacts          [DPI 6 remainder]
H  Conventions from observed code                    [Amany 6 → docs]
I  Risk & dependency map from ops                    [Amany 7 → critical-areas]
J  File/symbol backlog ONLY for gaps on critical ops [DPI 4 narrowed]
K  Doc reconciliation if --doc-source present        [DPI 9]
L  Partial or full unified docs per mode gate        [DPI 10]
M  Independent audit + comprehension                 [DPI 11 + I2 VER packs]
```

### 3.3 Phase reorder / merge map (current DPI → adopted)

| Current DPI phase | In `full` mode | In `operation_first` mode |
| --- | --- | --- |
| 0 Inventory | Unchanged first | Unchanged first (**A**) |
| 1 Profile + catalog | Unchanged | **B** light; defer exhaustive doc reading unless `--doc-source` |
| 2 Architecture | Early full reconstruction | **Deferred to F** after operations supply evidence |
| 3 Bootstrap/middleware | Full early | **C skim** then deepen per-operation in **E2** |
| 4 File/symbol batches | Large middle cost | **J last** among investigation work — only close gaps for confirmed operations + deps |
| 5 Execution traces | After file grind | **E core** — primary loop |
| 6 Database | After traces | **E4 inside loop** + **G** catalog pass |
| 7 Business domain/workflows | Late | **D early** + **E9** continuous |
| 8 Security/tests/ops | Mid/late | Fold security into **E2/E8**; tests/ops catalog after ops |
| 9 Reconciliation | Late | **K** when sources exist |
| 10 Unified docs | File-complete gate | Mode gate: operations complete + out-of-scope listed |
| 11 Auditor | End | End (**M**); also verify operation predicates |

**Merged conceptually (not new phases):** Amany Phases 1+4+5+7 → single **Operation Investigation Loop (E)**. Amany 8–10 → existing DPI/PI doc trees (projection), not a parallel methodology.

### 3.4 Business Operations as first-class objects

**Artifact (Markdown in target repo, template in kit `reference.md` later):**

`docs/deep-analysis/operation-backlog.md`

| Column | Purpose |
| --- | --- |
| Operation ID | e.g. `OP-SALES-POST` |
| Name / trigger | User-visible business operation |
| Priority | critical / high / medium (Amany P8/P10) |
| Status | planned / in_progress / traced / verified / blocked |
| Entry points | UI route/component, API, job |
| Trace ID | Link to `execution-traces.md` |
| Claim IDs | I1 `CLM-####` |
| Risk tags | finance, inventory, auth, deletion, offline, integration |
| Unresolved | Links to `unresolved-investigation-register.md` |

**Selection heuristics (instructional; reuse v2 critical_path confirm):** inventory entry points, Sales/Purchase/Inventory module names, Hangfire registrations (adapter hint), posting/delete/balance symbols, auth middleware. **User confirmation** required in `operation_first` / `critical_path` before locking the set.

---

## 4. Changes needed to existing phases and skills (design intent only)

| File | Planned change type (future implementation) | Purpose |
| --- | --- | --- |
| `skills/global/deep-project-intelligence/SKILL.md` | **Extend** with `operation_first` workflow section; keep Phases 0–11 for `full` | Adopt Amany order without breaking default |
| `skills/global/deep-project-intelligence/reference.md` | **Extend** §13/§14 with operation completion predicate; add operation-backlog template; document mode gates | Concrete trace requirements |
| `adapters/*.md` | **Extend** tips only (e.g. ASP.NET Hangfire already mentioned) | Help E5 without new agents |
| `skills/global/engineering-workflows/SKILL.md` | **Extend** Deep Reconcile entry to offer `operation_first` | Operator discoverability |
| `inventory.py` / `discover.py` / `project_state.py` | **No change** in this adoption design | Frozen scanners; I1/I2 integrity preserved |
| New agents / skills | **None** | Constraint |
| I3 investigations.json | **Not started** | Use unresolved register until I3 approved |

---

## 5. Continuous investigation context

### 5.1 Problem

Today, finishing DPI Phase 4 (file batches) before deep Phase 5/7 drops working memory of posting/Hangfire/auth interactions unless every fact was written to Markdown.

### 5.2 Design mechanisms (no new engine)

1. **One mission statement** at run start (Amany Role text, adapted to DPI paths) remains sticky in the skill for `operation_first`.
2. **`operation-backlog.md`** is the live checklist (Amany P14); update after every tool batch.
3. **Active operation working set** — while investigating `OP-*`, the agent must not switch to unrelated file-batch scoring until that operation hits a terminal status or an explicit blocker.
4. **I1 claims as durable cross-chat memory** — each durable finding: `project_state.py add-claim` + `add-evidence` with `layer` (`frontend`/`backend`/`database`/`job`/`integration`) and `claim_deps` paths (I2 fields already exist).
5. **Resume protocol** — on new chat: read `operation-backlog.md`, open in-progress OP, read linked trace + claim IDs, run `check-freshness` if state exists, then continue E — do not restart Phase 4 from zero.
6. **Projections secondary** — `project_state.py project` and unified docs refresh after operation milestones, not as the investigation driver.

---

## 6. Operation-level execution traces

### 6.1 Capture target

Extend usage of existing `docs/deep-analysis/execution-traces.md` (`reference.md` §3.4 / §13) so each **critical operation** has one trace (or a linked family) covering:

| Layer | Required content |
| --- | --- |
| Frontend | Screen/action/component path; client API call |
| API | Route/verb; DTO names |
| Middleware / auth | Components on path; order; short-circuit (reuse §12 questions for those components) |
| Handler → service → facade → repository | Symbols opened |
| Database | Tables/SPs/triggers touched; transaction scope |
| Jobs | Enqueued vs in-request; scheduler type (e.g. Hangfire) |
| Integrations | External calls |
| Inventory / accounting side effects | Balance/stock/ledger effects **or** explicit UNKNOWN after search |
| Errors | Exceptions, retries, rollback, compensation, UI fallback |

### 6.2 Operation completion predicate (Amany-aligned gate)

An operation may move to `traced` only when **all** hold:

1. End-to-end sequence recorded with file:symbol evidence (no invented hops) — §13.  
2. Sync vs async/job boundary explicit (side effects — Amany Phase 5).  
3. DB writes/SPs named **or** UNKNOWN with search terms (Amany Phase 4).  
4. Authz/tenancy on path named **or** absent-with-search (Amany Phase 3/7).  
5. At least one error/rollback path partially traced **or** documented absence.  
6. Related modules listed (Amany Phase 5).  
7. Risk tags from P10 considered (finance/inventory/auth/deletion/offline).  
8. Unresolved segments listed in `unresolved-investigation-register.md`.

`verified` (operation backlog) additionally requires I2 VER on the primary claims **or** Phase 11 auditor confirmation — without weakening I2’s “no auto-verify” rule.

### 6.3 Relationship to file coverage

- **`full` mode:** keep today’s “all in-scope files Fully Analyzed” before complete `docs/unified/`.  
- **`operation_first` mode:** proof report may complete when **confirmed operations** satisfy the predicate and out-of-scope areas are listed; remaining files stay `Discovered`/`Partially Analyzed` without pretending full-repo completion (aligns Amany P8 + v2 critical_path gate).

---

## 7. I1 / I2 integration (integrity preserved)

| Concern | Integration rule |
| --- | --- |
| Optional | `project_state.py init` remains optional for compatible runs |
| During E10 | Prefer `add-claim` / `add-evidence` for each operation finding; categories already include Business Rule, Execution Flow, Stored Procedure, Background Job, etc. (`project_state.py` `CATEGORIES`) |
| Evidence layers | Use I2 `layer` + kinds (`sql_object`, `job_registration`, `integration_call`) when writing evidence |
| Freshness | After E, `check-freshness` on evidence paths; stale ≠ rejected (I2 locked) |
| Verification | High-risk operation claims → `write-verifier-pack` + independent `record-verification`; investigating agent must not self-stamp `verified` |
| No duplication | Do not reimplement fingerprints, locks, or VER in Markdown; JSON remains authority when state exists |
| No I1/I2 schema changes in this adoption | Instructional integration only until a later plan explicitly extends schemas |

---

## 8. Migration and backward compatibility

| Guarantee | Strategy |
| --- | --- |
| Default DPI / Deep Reconcile without flags | Remains **`full`** Phases 0–11 as today |
| `/project-intelligence` | Unchanged |
| Existing `docs/deep-analysis/` trees | Valid; `operation-backlog.md` additive when `operation_first` used |
| I1 state without I2 fields | Still valid; `migrate-i2` unchanged |
| Scanners | `inventory.py` / `discover.py` / `scripts/kit.py` untouched |
| Target app source | Read-only preserved |
| Templates vs runtime | Kit keeps templates under `skills/.../`; analysis only under target `docs/deep-analysis/` |
| Machine paths | No hardcoding of Desktop PDF or Amany Windows paths; methodology text lives in kit docs/skills after implementation approval |
| Gradual adoption | Teams opt into `operation_first` for ERP deep understanding; `full` remains for exhaustive documentation campaigns |

---

## 9. Acceptance criteria (prove Amany methodology followed)

Future implementation is complete for this adoption only when:

| ID | Criterion |
| --- | --- |
| AC-A1 | `operation_first` (or equivalent named mode) is documented in DPI `SKILL.md` with the spine **A→M** and explicit mapping to Amany P1–P14 |
| AC-A2 | Default unflagged DPI run still matches today’s `full` phase order and Phase 10 file gate (compatibility test / checklist) |
| AC-A3 | `reference.md` defines operation-backlog template + operation completion predicate covering FE, API, middleware/auth, services, DB, jobs, integrations, inventory/accounting side effects, errors |
| AC-A4 | Skill text requires continuous context: backlog + in-progress operation before unrelated file-batch work |
| AC-A5 | Critical operations are prioritized over minor utilities in `operation_first` (Amany Phase 5 language retained) |
| AC-A6 | High-risk checklist (finance, transactions, auth, multi-tenancy, deletion, inventory/balances, integrations, offline) appears in operation predicate (Amany Phase 7) |
| AC-A7 | I1/I2 usage is specified as optional integrity layer; no change to auto-verify prohibition or freshness≠rejection |
| AC-A8 | No new permanent agents; no I3 queue required for adoption |
| AC-A9 | PI skill and frozen scanners unchanged |
| AC-A10 | Design cites concrete kit paths (`SKILL.md`, `reference.md` §12–§14, `project_state.py` commands, adapters) — satisfied by this document; implementation plan must keep citations current |

**Design-phase done criteria (this task):** This file exists and is internally consistent; no code modified.

---

## 10. How the Kit will follow Amany’s investigation context (summary)

1. **Same principles** as the PDF (P1–P14), not a parallel invention.  
2. **Same continuous mission**, with `operation-backlog.md` + I1 claims replacing fragile chat-only memory.  
3. **Same path formula**, enforced as the Operation Investigation Loop writing `execution-traces.md` before mass documentation.  
4. **Same prioritization** of critical business operations and high-risk financial/inventory/auth areas.  
5. **DPI artifacts retained** (inventory, registries, middleware registry, traces, unified docs, auditor).  
6. **I1/I2 retained unchanged** as integrity (claims, evidence, freshness, independent VER).  
7. **Compatibility** via default `full` mode; Amany-aligned behavior is `operation_first` / confirmed `critical_path`.

---

## 11. Out of scope / unresolved

| Item | Notes |
| --- | --- |
| Implementing SKILL/reference edits | Requires separate implementation approval |
| I3 supervised INV/APR | Not part of adoption design execution |
| Automatic Hangfire/graph extraction in Python | Not required; adapters + agent tracing suffice for methodology adoption |
| Generating `.cursor/rules` inside DPI | Optional later; PI/project ownership preferred |
| Empirical Amany corpus replay | Blocked until corpus path supplied (see audit) |

---

## 12. Recommended next step after approval

1. Approve this design.  
2. Author a **narrow implementation plan** (DPI `SKILL.md` + `reference.md` + workflow entry only; no `project_state.py` / scanner changes).  
3. Stop again for implementation approval — do not silently code.
