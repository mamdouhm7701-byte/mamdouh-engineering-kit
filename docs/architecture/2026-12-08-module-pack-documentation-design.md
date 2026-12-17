# Amany-Benchmark Module Pack — Documentation Output Design

<!-- kit:mamdouh-engineering-kit -->

**Status:** APPROVED — implemented in DPI §21.9 + module-pack templates (see implementation plan)  
**Date:** 2026-12-08  
**Decision:** Approach A — five-file Module Pack (no fundamental change)  
**Constraint:** Limited change to DPI **output responsibility** only. No new kit, no new agents/engines, no new pipeline. Preserve `operation_first`, `deep-analysis`, I1/I2 optional helpers, and Understanding-First Freeze.

**Samples used**

| Corpus | Path |
| --- | --- |
| Amany Documentation (benchmark) | `/Users/moelshaer/Desktop/Documentation` (~50 files; 9 system + 8 modules × 5) |
| Kit Documentation (current output) | `/Users/moelshaer/Desktop/Documentation kit` (19 files; 9 system + module README pointers) |
| Content comparison report | User report 2026-12-08 (conflicts re-checked against C# in current repo; no live DB) |

**Related kit docs:** [`amany-methodology-adoption-design.md`](amany-methodology-adoption-design.md), [`understanding-first-freeze.md`](understanding-first-freeze.md), DPI `reference.md` §21.9.

---

## Goal

Match Amany’s **daily navigability** (open any module folder and understand it) while keeping the kit’s **deeper verified analysis** and honesty labels.

Success is not file count. Success is:

> A new developer opens `Documentation/Modules/Sales/` and can understand the module and work on it without asking someone else — and without needing `docs/deep-analysis/` first.

---

## §1 — Output tree and self-contained module contract

### Approved

Locked with the three companion rules:

1. `docs/deep-analysis/` remains the investigation and detailed-evidence store.  
2. Module files present the same understood facts in an organized, readable form.  
3. Keep `[VERIFIED]` / `[INFERRED]` / `[UNKNOWN]` / `[NEEDS INVESTIGATION]` without turning docs into heavy audit reports.

### Tree

```text
Documentation/
  PROJECT_OVERVIEW.md
  REPOSITORY_MAP.md
  BACKEND_ARCHITECTURE.md
  FRONTEND_ARCHITECTURE.md
  DATABASE_ARCHITECTURE.md
  BUSINESS_MODULES.md          # index only — not the knowledge base
  CROSS_MODULE_FLOWS.md        # cross-module flows only
  TECHNICAL_RISKS.md
  DEVELOPMENT_GUIDELINES.md
  Modules/
    README.md
    <Module>/
      README.md
      DOMAIN.md
      API_AND_UI.md
      WORKFLOWS.md
      INTEGRATION.md

docs/deep-analysis/            # unchanged role: backlog, traces, registries, proof report
  operation-backlog.md
  execution-traces.md
  ...
```

### Self-containment test

If the rest of the repo docs were closed, opening one module folder alone must still answer: responsibility, main rules, main screens/APIs, main workflows and side effects, and critical relationships.

| Allowed | Forbidden |
| --- | --- |
| Cite paths/methods/lines as evidence inside the prose | Module that only says “see traces `OP-SALES`” instead of explaining |
| Optional footer link to `execution-traces` for deeper investigation | Repeating full workflow steps across multiple of the five files |
| Explicit `[UNKNOWN]` / `Not opened in this pass` | Inventing rules to make a file look complete |
| Short Coverage block at the top of each file | Long auditor-style coverage percentages as the main content |

### Layer roles

| Layer | Role |
| --- | --- |
| `Documentation/` (root) | System map, cross-cutting flows, risks, guidelines |
| `Documentation/Modules/<M>/` | **Daily reference** for the module — self-contained enough to work |
| `docs/deep-analysis/` | Investigation journal, resume state, long traces, proof report |

### Anti-duplication / anti-hopping

- One operation lives primarily in `WORKFLOWS.md`.  
- Other files may point to that section in one line; they must not re-list every step.  
- `DOMAIN` owns rules/entities/states; `API_AND_UI` owns routes/permissions/screens; `INTEGRATION` owns boundaries/jobs/facade calls.

---

## §2 — Five-file templates (real content, not empty headings)

**Governing rule:** every required section either holds code-backed content or an explicit `Not opened` / `[UNKNOWN]` statement. Empty headings are a failed deliverable.

Shared header pattern (Amany style + light kit labels):

1. Coverage — what was body-traced / call-site only / not opened.  
2. Body — operational facts with real paths.  
3. Labels on sensitive claims only — not on every sentence.  
4. Optional footer: `Deeper investigation: docs/deep-analysis/execution-traces.md#…`

### `README.md`

**Owns:** quick entry — what the module is, what was covered, main responsibility, registration.

**Must include:** Coverage; Responsibility from opened handlers; Registration/facades/jobs; project path; what this module does not own when known; short pointers to `WORKFLOWS` sections.

**Must not include:** full workflow steps; full API tables; full domain rule catalogs.

### `DOMAIN.md`

**Owns:** business rules, entities/tables seen in opened code, quantity signs, branch flags, states (posted/complete/opening/acceptance), named validation errors tied to rules.

**Must not include:** full create/delete sequences; full endpoint lists; inventing unopened tables.

### `API_AND_UI.md`

**Owns:** HTTP/route/action/permission/Vue mapping; pointers to `WORKFLOWS` for behavior; explicit not-opened routes/screens.

**Must not include:** stock/posting step narratives (those stay in `WORKFLOWS`).

### `WORKFLOWS.md`

**Owns:** end-to-end operations (create/edit/delete/post/…). Numbered steps from opened code, side effects (stock/dealer/GL/jobs), error/rollback notes, short mermaid/text sequence for critical ops.

**Golden rule:** understanding one operation must not require reading all five files. Others may point here.

**Must not include:** “see OP-* instead of steps”; invented missing steps.

### `INTEGRATION.md`

**Owns:** implemented facades; outbound/inbound calls; jobs; procedures; remaining relationship gaps.

**Must not include:** full UI catalogs; full internal create narratives.

### Information home map

| Fact | Home file |
| --- | --- |
| Responsibility + registration | `README` |
| Rule / quantity sign / entity state | `DOMAIN` |
| Route + permission + Vue | `API_AND_UI` |
| Operation steps + side effects + in-context errors | `WORKFLOWS` |
| Facades / jobs / cross-module calls | `INTEGRATION` |
| Long resume/trace detail | `docs/deep-analysis/` |

Root `BUSINESS_MODULES.md` remains an **index** into module folders (Amany pattern).

### Empty-heading rejection

A module pack fails if: headings lack content or explicit unknown; `README` cannot state responsibility from opened code; `WORKFLOWS` defers to traces instead of writing steps; or one operation requires reading all five files to recover the sequence.

---

## §3 — DPI output responsibility (limited change)

### Non-goals

No new Python pipeline, no new agents, no I3–I8, no change to I1/I2 contracts, no replacement of `operation_first` investigation.

### Investigation → Module Pack projection

Keep existing spine A→E (discover → select → Operation Investigation Loop). After critical/high operations for a module are `investigated` or externally `blocked`:

1. Project readable Module Pack files per §2 (partial packs allowed with honest Coverage).  
2. Refresh root index/cross-flow files as needed (`BUSINESS_MODULES.md`, `CROSS_MODULE_FLOWS.md`, …).  
3. Write `docs/deep-analysis/project-understanding-report.md` + chat summary.

Do **not** mark the understanding run done while critical/high backlog items remain `not_started` / `in_progress` / `partially_investigated` (existing rule).

Modules with no selected operations: omit the folder, or write a README that states out-of-scope — never five empty templates.

### Sources: backlog / traces / I1/I2

| Source | Role | Not a substitute for |
| --- | --- | --- |
| `operation-backlog.md` | Which operations belong to the module and status | Writing `WORKFLOWS` |
| `execution-traces.md` | Investigation journal / resume depth | Daily developer reading |
| I1 claims/evidence | Optional durable claim ids | Required columns in every section |
| I2 freshness/VER | Optional before proof report | Gate that blocks writing modules |

Rewrite verified understanding into §2 prose. A module that only links to `OP-*` fails projection. If a trace has a fact the module omits, that is a projection failure.

### Preserving existing documentation

1. `<!-- deep-analysis:manual -->` (file or tree) or user forbid → write `Documentation.generated/` and say so (extend current §21.9 rule to five-file modules).  
2. Merge, do not blind-replace: read current file; keep still-correct facts; update changed/completed sections.  
3. On contradiction with new evidence: correct with citation, or mark `[NEEDS INVESTIGATION]` — never silently drop the conflict.  
4. Never invent to fill gaps.  
5. Do not overwrite `docs/project-context/` files marked `<!-- project-intelligence:manual -->`.  
6. Never delete `docs/deep-analysis/` traces/backlog because modules were written.  
7. Partial refresh: update that module’s five files + affected index/cross-flow lines only.

### Success criterion — `Modules/Sales/` gate

A new developer, using **only** `Documentation/Modules/Sales/`, must answer:

| ID | Question | Home |
| --- | --- | --- |
| S1 | Sales responsibility and registration? | `README` |
| S2 | Branch/domain rules affecting sales invoice create? | `DOMAIN` |
| S3 | Routes/permissions/screens for create and delete? | `API_AND_UI` |
| S4 | Sales create steps + stock/dealer/GL/jobs + post-save failure behavior? | `WORKFLOWS` |
| S5 | Sales delete steps + posted constraints + balance/dealer effects? | `WORKFLOWS` |
| S6 | Who calls whom (Item/Dealer/Account/ZATCA/QR)? | `INTEGRATION` |
| S7 | What remains unopened? | Coverage blocks |

**Pass:** S1–S7 answered in readable prose with code citations; gaps explicit.  
**Fail:** pointer-only README; operation requires traces to understand sequence; gaps filled by invention.

`project-understanding-report.md` records a one-line Module Pack self-containment result per written module — not a new benchmark engine.

### Future implementation touch list (narrow)

| Touch later | Do not touch for this design |
| --- | --- |
| DPI `SKILL.md` F–M / deliverable wording | New Python engines |
| DPI `reference.md` §21.9 + module templates | New agents / I3–I8 |
| `docs/GUIDE.md` one-line shape note if needed | I1/I2 contract changes |
| | Redesign of PI `project-context` |

---

## §4 — Content remediation from 2026-12-08 comparison report

Shape (Approach A) does **not** by itself fix wrong sentences. After (or as part of) Module Pack projection for this ERP, apply the following content rules. Conflicts were re-checked against C# in the current repo on 2026-12-08; no live DB.

### Must correct (Amany more accurate on current code)

| Topic | Wrong / over-general kit wording | Correct behavior to document | Primary home |
| --- | --- | --- | --- |
| Standard sales invoice delete | Shared path implied stock restore for sales delete | `DeleteSales.UpdateItemBalance` is `Task.CompletedTask` — this UI delete does **not** restore item balance | `Modules/Sales/WORKFLOWS.md` (+ DOMAIN note if needed) |
| Purchase delete vs posted | “Posted documents cannot be deleted” applied as if universal | Purchase delete path checked does **not** enforce `IsPosted` the way sales does | `Modules/Purchase/WORKFLOWS.md` |
| Purchase auto-posting | Collapsed into sales-like job wording | Purchase automatic posting runs **in-request** via `AccountFacade.PostTransactionToGL`, not the sales Hangfire job pattern | `Modules/Purchase/WORKFLOWS.md` + `INTEGRATION.md` |

Do not re-introduce the over-general “sales delete restores stock” claim when projecting from traces.

### Must complete (Amany present; kit missing)

| Topic | What to document when opened | Primary home |
| --- | --- | --- |
| Idempotency | Purchase/inventory create path protection; key stored before handler; HTTP 409 on replay; key removal after failed request and retry implications | `Modules/Purchase/WORKFLOWS.md` (and Inventory if that path is traced) |
| Manual voucher | Manual voucher replaces account stored balance behavior and updates dealer balance as implemented | `Modules/Accounts/WORKFLOWS.md` + `DOMAIN.md` |

Until opened: leave explicit `[UNKNOWN]` / `Not opened` — do not invent.

### Must preserve (kit deeper / opened where Amany left Not opened)

Carry these into the appropriate module files (not only root summaries or traces):

| Topic | Preserve into |
| --- | --- |
| ERP posting procedure voucher line shape (customer, discount, safe, sales, tax, paid, …) | `Modules/Accounts/DOMAIN.md` and/or `WORKFLOWS.md` |
| Dual posting procedure scripts (C# matches ERP script; Accounts copy shorter) | `Modules/Accounts/INTEGRATION.md` |
| Unpost does not rewrite `CurrentDebit`/`CurrentCredit`; tree vs stored column including canceled lines | `Modules/Accounts/WORKFLOWS.md` + `DOMAIN.md` |
| Salla webhook (no signature; tenant admin impersonation; credit invoice only when delivered) | `Modules/Sales/INTEGRATION.md` or Integrations module if that folder exists from evidence |
| POS / restaurant / concrete families (separate commands; concrete sales vs delivery stock; offline outbox) | `Modules/Sales/WORKFLOWS.md` + Coverage honesty for any still-unopened slice |
| Stocktaking close overflow/shortage; transfer accept moves stock, reject does not; partial-close risk if evidenced | `Modules/Inventory/WORKFLOWS.md` |

### Acceptance criteria (design)

| ID | Criterion | Check |
| --- | --- | --- |
| AC-1 | `Documentation/Modules/<Module>/` uses exactly the five filenames in §1 when a module pack is written | File tree review |
| AC-2 | Module pack passes self-containment test in §1; no OP-* link replaces workflow prose | Sales gate S1–S7 |
| AC-3 | `docs/deep-analysis/` remains source of investigation detail; modules are readable projections | Spot-check: module explains create without requiring traces first |
| AC-4 | Manual marker / forbid-overwrite still produces `Documentation.generated/` (or equivalent beside) | Marker test |
| AC-5 | Sales delete / purchase delete-posted / purchase in-request posting documented per §4 corrections when those ops are in scope | Diff against comparison report + C# citations |
| AC-6 | Idempotency + manual voucher either documented from opened code or explicitly `Not opened` | Module Coverage / WORKFLOWS |
| AC-7 | Kit-only strengths in §4 “preserve” appear in module files, not only in thin root notes | Module file grep/read |
| AC-8 | Implementation changes only DPI skill/reference(/GUIDE) output wording — no new engines/agents | Diff scope |

---

## What this design does *not* claim

- It does not claim every sentence in Amany’s corpus will appear after one kit run. Coverage follows what was investigated.  
- It does not claim root architecture files will automatically match Amany’s byte depth; Module Pack is the prioritized daily-use gap. Root depth can be a later pass if needed.  
- It does not authorize inventing rules to close Amany-only topics before code is opened.

---

## Implementation gate

Implementation plan: [`2026-12-08-module-pack-implementation-plan.md`](2026-12-08-module-pack-implementation-plan.md).  
Kit output responsibility updated in DPI `reference.md` §21.9, `SKILL.md`, and `state-templates/module-pack/`. Re-install the kit into Cursor when you want agents to pick up the change. ERP content remediation (§4) applies on the next documentation run against that product — it is not hardcoded into the kit.
