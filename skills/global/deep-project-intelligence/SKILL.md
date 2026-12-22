---
name: deep-project-intelligence
description: Deep mode only. Understands a repository by mapping it, tracing critical operations, and documenting verified findings. Use when the user asks to understand a project, run deep project intelligence, or reconcile docs with code. Do not use it for a routine question, a small fix, or session start. Never modify application source.
---

<!-- kit:mamdouh-engineering-kit -->

Resolve bundled scripts relative to this loaded SKILL.md. Substitute its actual directory for Cursor example paths on other hosts. Keep the repository as working directory.

# Deep Project Intelligence — Universal Understanding Engine

Investigate the open repository as an experienced senior team would: architecture, bootstrap, middleware, runtime, data, integrations, business rules, security, tests, and operations. Reconcile zero or more existing documentation sources against code. Never modify application source or delete original documentation.

Follow [reference.md](reference.md) for schemas, evidence, coverage, templates, auditor rules, and **Operation-First Intelligence** (§21). After stack detection, load the matching file under [adapters/](adapters/) (or `adapters/generic.md`). Adapters are investigation starting points, not assumptions.

## Investigation modes

| Mode | When | Gate |
| --- | --- | --- |
| `operation_first` | **Default** for Deep Project Intelligence / “understand this project” / Operation-First | One continuous Investigation Context: discover → critical operations → full-path traces → risks → document what was understood. Phase 10 unified docs may be partial; Operation Backlog + §21.5 predicate gate the proof report |
| `full` | User explicitly asks for `full` / documentation campaign / Phases 0–11 file coverage | Existing Phases 0–11; Phase 10 requires in-scope files `Fully Analyzed` |
| `critical_path` | User names a shorter critical-path scope | Prefer the Operation Investigation Loop for that scope; do not wait for staged confirmations |
| `incremental` | Subsequent understanding run with existing state | Reuse valid evidence; invalidate via fingerprints + call/SQL graph; reinvestigate only affected ops; `--full-audit` forces re-verify |

**Success criterion:** same depth and **reliability** a careful principal-architect Module Pack would give — without stopping the user at every stage. A developer who opens any written `Documentation/Modules/<Module>/` folder can work from create/delete (and each major document-type family found in that module) with side effects, errors, and explicit unknowns — without asking a teammate and without reading `docs/deep-analysis/` first. For stock/dealer documents, create **and** delete must state what happens to ItemStores, dealer balance, and GL (in-request vs job vs no-op vs Not opened) with Body-traced citations — vague “updates balance” is failure. **Topic completeness beats file/word count:** finishing Pass 2 sales siblings while §21.12 inventory-beyond-stocktaking, finance edits, org auth, or Mobile edit/delete rows are missing is failure. **Document-ops parity alone is not done:** packs that cover create/delete effects but omit the daily map (Vue screen↔route tables, read/settings route inventory, SQL procedure/view catalog, frontend stack/build/`VUE_APP_*` keys, AI tool **name** list) still fail — even at full WORKFLOWS section counts. Breadth may exceed a prior pack only **after** Pass 1 checklists are complete. Five empty or pointer-only module files are failure. Documentation volume, test counts, and agent counts are not success metrics.

**Do not stop early — auto-continue.** Treat understanding as one continuous loop until done:

1. After each operation batch, update `operation-backlog.md` / traces, then **immediately** start the next critical/high item — do not wait for the user, do not ask “should I continue?”, do not end the turn with only a status summary.
2. Keep investigating until every **critical/high** backlog item is `investigated` or `blocked` by a real external limit (live DB only, missing source/binary, inaccessible sibling).
3. Do **not** write final `Documentation/` or a “done” `project-understanding-report.md` while critical/high items remain `not_started`, `in_progress`, or `partially_investigated`. Interim notes may go under `docs/deep-analysis/` labeled **INCOMPLETE**.
4. Opening thousands of files to `Discovered` is not completion. Prefer finishing selected operation traces (including unread procedure bodies on those paths) over cosmetic file-coverage percentages.
5. Only if the **platform** hard-stops the session (context/tool limit): write a one-line resume command into the backlog **Next action** and stop. Otherwise keep going in the same investigation. Still never claim `100%` when true blockers remain.

I1/I2 (`project_state.py`) plus `intelligence_index.py` form the **incremental code intelligence** path: first run still does full §21.5 depth; subsequent runs reuse valid evidence after dependency-aware invalidation. Depth proof remains the Operation Investigation Loop — claim IDs never replace opened overrides.

`/project-intelligence` is unchanged and does not activate these modes.

## Hard Execution Rules

- Never modify application source, tests, package manifests, lockfiles, migrations, SQL objects, environment files, CI config, or original documentation.
- Never silently skip files. Every walked file gets an explicit status; every exclusion states a reason.
- Never invent endpoints, tables, procedures, permissions, workflows, or business rules.
- Never confuse file discovery or symbol discovery with behavior analysis or verified execution.
- Never mark a file or symbol `Fully Analyzed` from its name or declaration alone.
- Never claim live database inspection when only scripts, migrations, or ORM models were read.
- Never read `.env` secrets, private keys, or credential files; never copy passwords, tokens, keys, or connection strings (a public service address may link client to host).
- Git is read-only: use read-only git commands only. Never run a git command that changes the working tree, the index, or a branch. Do not record author emails or secrets.
- Do not run install, build, migration, or start commands to write documentation. Copy commands from files and cite them.
- Never write `100%` understanding. File or symbol coverage may report `100%` only when every in-scope file and important symbol is `Fully Analyzed` and verified.
- Never generate final unified docs as complete while mandatory phase work or in-scope files remain unfinished. Persist after every batch; resume from `.checkpoint.json` and `file-analysis-registry.md`.
- Preserve `<!-- deep-analysis:manual -->` and never overwrite `docs/project-context/` files marked `<!-- project-intelligence:manual -->`.
- Do not force a project into ERP, web, or any other classification without evidence.

## Phase 0 — Repository and Project Discovery

Run `inventory.py` from the repository root to initialize or resume `docs/deep-analysis/source-inventory.md`, `file-analysis-registry.md`, and `.checkpoint.json`.

Machine install (macOS / Linux):

```bash
python3 "$HOME/.cursor/skills/mamdouh-engineering-kit/global/deep-project-intelligence/inventory.py" .
```

Machine install (Windows PowerShell):

```powershell
python "$env:USERPROFILE\.cursor\skills\mamdouh-engineering-kit\global\deep-project-intelligence\inventory.py" .
```

Project install:

```bash
python3 .cursor/skills/deep-project-intelligence/inventory.py .
```

Flags: `--doc-source "Label=path"` (repeatable), `--include-siblings` (one parent level only), `--batch-size 25`, `--refresh` only when explicitly requested. Manual-registry and checkpoint recovery uses [reference.md](reference.md) §1.1. If the script refuses an output path outside the repository, stop.

Verify the inventory accounts for docs, manifests, code, database artifacts, configs, infra, tests, and build/deploy scripts, and that every exclusion has a reason.

Incremental intelligence state (recommended on understanding runs so later runs can reuse evidence; I1 claim stores are not required for a first-pass Operation-First proof report):

```bash
python3 "$HOME/.cursor/skills/mamdouh-engineering-kit/global/deep-project-intelligence/project_state.py" init .
python3 "$HOME/.cursor/skills/mamdouh-engineering-kit/global/deep-project-intelligence/intelligence_index.py" update .
```

`inventory.py` also refreshes the intelligence index after each inventory. State lives under `docs/deep-analysis/state/`. See [reference.md](reference.md) §19–§21.11. Never modify application source. Kit engines stay frozen except this incremental path — see [docs/architecture/understanding-first-freeze.md](../../../docs/architecture/understanding-first-freeze.md).

## Operation-First Intelligence (`operation_first`) — default understanding path

Treat this as **one continuous Investigation Context** (Principal Architect investigating a production system), not a checklist of documentation jobs. Prefer Business Impact Prioritization: critical business operations over minor utilities and exhaustive file cosmetics. **Understand first; document what you understood.**

**A — Repository Discovery.** Run Phase 0 inventory. Discover solutions, FE/BE apps, DB scripts/SPs, shared libraries, jobs, integrations, auth, tests, config, build/deploy. Do not confuse file discovery with business understanding.

**B — Domain and layer map.** Sketch modules, main entities, transaction types, shared services, cross-module deps, financial/inventory surfaces; deepen backend/frontend/database architecture enough to follow real calls. Avoid exhaustive file-by-file documentation here.

**C — Auth and lifecycle skim.** Trace startup/middleware/auth registration enough to follow operations; deepen Organization admin ops and host bootstrap (CORS, SignalR/backplane, integration clients, startup tasks, config key names) in Pass 1 when those files exist.

**D — Critical Operation Selection.** From source evidence (routes, commands, posting/delete/balance symbols, job registrations, module boundaries, org/AI/mobile/finance masters), write `docs/deep-analysis/operation-backlog.md` ([reference.md](reference.md) §21). Score by financial impact, inventory impact, transaction complexity, cross-module deps, shared services, background processing, integrations, and business criticality. **Select every major operation family found in evidence** (e.g. standard sales **and** distinct POS/restaurant/concrete handlers if separate, purchase/**purchase-return**/PO, inventory **add/issue/scrap/transfer**, stocktaking close with each save/post boundary, posting/unpost, balances, delete/void, manufacturing, finance create/**edit**/delete, chart-of-accounts and payment masters when present, key integrations, offline paths, **Organization login/auth + admin ops**, **Mobile create/edit/delete/bulk**, **AI chat stream + tools** when those projects exist) — not a thin sample. Put inventory-beyond-stocktaking and finance **edits** on Pass 1 — not behind Pass 2 sales siblings. Mark them `selected`, list once in chat, and **proceed immediately**. Do **not** wait for staged user confirmation. If the user interrupts with a shorter/longer set, honor that and continue.

**Depth before breadth (mandatory order).** Seed Pass 1 from **[benchmark-topic-catalog.md](state-templates/benchmark-topic-catalog.md)** × evidence in **one** selection pass (§21.12) — do **not** learn Pass 1 topics only from successive external gap reports. Do **not** Body-trace or project POS/restaurant/sales-returns/concrete (Pass 2) until every catalog row that exists in evidence is Body-traced or `Not opened`. Catalog covers root maps (TFMs, Framework project names, Vuex/axios/build modes/`VUE_APP_*`/config group names, SQL catalog), standard sales depth, purchase+return/PO, inventory shared paths + add/issue/scrap/transfer + stocktaking, Accounts post/unpost/vouchers, Financial create/**edit**/masters, Organization login/password/branch/user/tickets/locked-period/fiscal/licensing, Mobile create/edit/delete/bulk, AI stream/SSE/tools/**name list**/monitor/retry, and the **daily developer map** (screen↔route for write ops + read/settings route inventory). **Pass 2** only after that. Extra sales-sibling words while catalog Pass 1 rows are missing = **failed** run.

**Speed of execution (same depth, less ceremony).** Same Pass 1/2 coverage and §21.5 predicates — cut wall-clock via write budget ([reference.md](reference.md) §21.10) and incremental reuse (§21.11): during the investigation loop update only `operation-backlog.md` (status + Next action), append **compact** `execution-traces.md` entries, and **record I1 evidence/claim_deps** for opened symbols (reuse `find-evidence` when validity=`valid`). Do **not** write/merge `Documentation/`, Module Packs, root Architect files, or a done `project-understanding-report.md` mid-run; keep chat to at most a one-line progress note when continuing (no backlog dumps). Run `inventory.py` at discovery/resume and when a new path must enter scope — not after every operation batch. After Pass 1, investigate independent Pass 2 families in parallel only when explicitly requested and permitted and the session can dispatch subagents (each still meets §21.5 alone; use `doc-lock` per module; sequential if parallel is unavailable). **Single projection:** when all critical/high items are `investigated` or externally `blocked`, run the projection gate once, then write/merge all Module Packs + root `Documentation/` + the proof report in one pass. On subsequent runs: `intelligence_index.py update` → `check-freshness` → reinvestigate only invalidated ops; `check-freshness --full-audit` when the user asks for a full audit.

**E — Operation Investigation Loop** (for each selected operation, Pass 1 then Pass 2). Follow real callers; never infer from names alone. For each operation, append a **compact** Operation Execution Trace in `execution-traces.md` (full prose waits for projection): entry points; ordered `file:symbol` hops with **line ranges** for Body-traced methods; mark Call-site only vs Body-traced vs Not opened; sync vs job; side effects; named error/result codes; Result checked/discarded; create+delete notes; where a partial read stopped; unknowns. Still open every override and posting/job body the §21.5 predicate requires — a schedule call site is never enough to narrate the job’s writes.

1. Frontend screen and user action  
2. Router, state, and API request  
3. API endpoint and controller  
4. Middleware, authentication, and authorization (including whether middleware `Result`/status is **checked** or only awaited/discarded)  
5. Services, facades, repositories, shared logic — **open each document-type override** (e.g. delete/create subtype methods); never treat the shared base virtual as the subtype behavior  
6. Database tables, stored procedures, triggers, transactions  
7. Background jobs, queues, scheduled execution vs in-request side effects  
8. External integrations  
9. Inventory and accounting side effects (create **and** delete/void paths when both exist)  
10. Validation and business rules (including empty-statement / always-fail branches when present in opened code)  
11. Error handling, rollback, retries, recovery, idempotency key lifecycle when middleware exists on the path  
12. Related operations and cross-module dependencies  

Label every finding `[VERIFIED]` / `[INFERRED]` / `[UNKNOWN]` / `[NEEDS INVESTIGATION]`. Do not claim runtime behavior from registration alone without tracing the path. Update the Operation Backlog after each batch only to resume honestly. Init state on the first understanding run; `add-evidence` for opened path:symbol (reuse existing `valid` EVD for shared methods). Claim IDs help invalidation — they are not proof the §21.5 predicate is met. Investigation must not self-stamp `verified`.

**Operation completion.** Statuses: `not_started` | `in_progress` | `partially_investigated` | `investigated` | `blocked`. Assess dimensions independently. Unknown stays unknown — never silently complete. An operation is `investigated` only when the §21.5 predicate is met — for stock/dealer types that includes a **Document-type card + Effect contract for create and delete** (item 37), not numbered create steps alone. Finishing only “happy-path create” while delete, posting, or a sibling document-type family in the same module remains unopened is **not** module completion — keep those items on the backlog as critical/high when evidence showed them.

**Resume.** On a new session: read `operation-backlog.md` and traces; if I1 state already exists optionally run `check-freshness`; continue the in-progress operation. Never fabricate continuity that is not in persisted files.

**F–M after prioritized operations (single projection).** Only after Pass 1 depth spine, the **§21.12 fact checklists** that apply to evidence, and other critical/high backlog items are `investigated` or externally `blocked`: pass the **projection gate** once ([reference.md](reference.md) §21.9–§21.10, §21.12), then in **one** write/merge pass produce the **Architect Documentation Pack** under the target repo’s `Documentation/` — root files `PROJECT_OVERVIEW.md`, `REPOSITORY_MAP.md`, `BACKEND_ARCHITECTURE.md`, `FRONTEND_ARCHITECTURE.md`, `DATABASE_ARCHITECTURE.md`, `BUSINESS_MODULES.md` (index), `CROSS_MODULE_FLOWS.md`, `TECHNICAL_RISKS.md`, `DEVELOPMENT_GUIDELINES.md`, plus a **five-file Module Pack** for each major module with investigated operations: `Documentation/Modules/<Module>/{README,DOMAIN,API_AND_UI,WORKFLOWS,INTEGRATION}.md` (templates under [state-templates/module-pack/](state-templates/module-pack/)). Expand compact traces into self-contained daily Module Pack prose here — not pointer-only READMEs to `docs/deep-analysis/`. Keep resume state in `docs/deep-analysis/` (`operation-backlog.md`, `execution-traces.md`). Also write `docs/deep-analysis/project-understanding-report.md` and paste a chat summary. Prefer business understanding over registry volume. A long “Still open” list of untraced major handlers means the run is **not finished** — return to the Operation Investigation Loop.

If mode is `full`, ignore this spine and use Phases 0–11 below in order.

## Phase 1 — Project Classification and Technology Detection

Write `docs/deep-analysis/project-profile.md` per [reference.md](reference.md) §16: project type(s), business domain if evidenced, languages, frameworks, runtimes, package managers, build systems, deployment model, databases, external services, FE/BE boundaries, and architecture style (monolith, modular monolith, microservices, distributed, hybrid, library/SDK, CLI, unknown). Support multiple independently deployable projects in one repo. Prefer `Unknown` / `Not Applicable` over a forced label. Select adapter(s) from [adapters/](adapters/).

If prior documentation sources exist, read every file completely (do not skip by similar filenames): extract atomic claims, business rules, named classes/methods/endpoints/tables/procedures/permissions/workflows, dependencies, assumptions, and suspected outdated statements into `knowledge-catalog.md` with exact source label, document path, and section heading. If none, record `0 prior documentation sources` and continue.

## Phase 2 — Application Boundaries and Architecture Reconstruction

From imports, references, DI, calls, config, and execution paths — not folder names alone — reconstruct boundaries, modules, layers, dependency direction, shared libraries, public interfaces, cross-project deps, patterns, violations, cycles, and extension points into `docs/deep-analysis/backend-analysis.md` / architecture notes and later `docs/unified/system-architecture.md`. Mark architectural claims with evidence statuses from [reference.md](reference.md) §10.

## Phase 3 — Bootstrap, Lifecycle, Configuration, and Framework Internals

Trace process entry points, startup order, config loading, DI/service registration, middleware/guards/interceptors/filters/pipes/hooks/plugins, auth handlers, exception handlers, hosted/background startup, and shutdown hooks. Write `docs/deep-analysis/application-lifecycle.md` and `docs/deep-analysis/middleware-registry.md` using [reference.md](reference.md) §12 and the selected adapter. A component that exists is not “global” until registration and scope are traced.

## Phase 4 — File and Symbol Analysis

Process pending files from `file-analysis-registry.md` in batches (about 15–25). Open bodies; extract important symbols into `symbol-analysis-registry.md` with relationships: calls, implements, extends, imports, injects, registers, publishes, subscribes, reads, writes, validates, authorizes, depends on. Update registries after every batch; follow [reference.md](reference.md) §1.1 for re-read, `inventory.py` resume, and manual-registry recovery. An opened file is not an analyzed file.

## Phase 5 — Runtime Flow and Dependency Tracing

Reconstruct important flows in `execution-traces.md` using [reference.md](reference.md) §13: entry → middleware/guards → routing → handler → services → domain → data access → DB/external → response (adapt to the stack). Cover HTTP/UI/CLI/jobs/events/queues/websockets as present. Trace branches, async, retries, transactions, error propagation, idempotency, concurrency. Untraced in-scope entry points remain unresolved and block Phase 10 completion.

## Phase 6 — Database, Data, and Integration Analysis

Fill `database-analysis.md` from repository artifacts only unless live DB inspection was explicitly authorized. Trace business operations to data read/written. Document APIs and integrations (REST/GraphQL/RPC/WebSocket/gRPC/webhooks/brokers/files): contracts, auth between services, retries/timeouts, failure behavior. Record model/migration/script/API/UI mismatches as `Potential Gap` or `[NEEDS INVESTIGATION]`, not as verified bugs without evidence.

## Phase 7 — Business Domain and Workflow Reconstruction

Build domain language notes ([reference.md](reference.md) §6), business process and business rules catalogs, and business-to-code traceability ([reference.md](reference.md) §14). Do not invent requirements. Use gated `Missing / Not Implemented` only per §10. Read history with read-only git into `history-evidence.md` ([reference.md](reference.md) §7).

## Phase 8 — Security, Testing, and Operations Analysis

Investigate authn/authz, permissions, secrets handling, validation, tenant isolation, and sensitive data paths — distinguish verified issues, potential risks, and needs-investigation. Map tests to behaviors they actually cover; existence of a test file is not full coverage. Document build/CI/CD, deploy, config sources (names only for secrets), logging/metrics/health, workers, and failure recovery when present.

## Phase 9 — Evidence Reconciliation and Gap Investigation

Cross-validate documentation sources vs code (`documentation-comparison.md`, `codebase-validation.md`). Record undocumented knowledge (`gap-analysis.md`). Classify items in `traceability-matrix.md` / `conflicts.md`. Maintain `docs/deep-analysis/evidence-registry.md` and `unresolved-investigation-register.md` ([reference.md](reference.md) §10, §16).

## Phase 10 — Documentation Generation

Do not generate `docs/unified/` while any in-scope file remains `Not Started`, `Discovered`, `Opened`, `Partially Analyzed`, or `Requires Further Investigation`, or while mandatory traces/middleware/business-to-code links from prior phases are still pending. Proceed only once every in-scope file is `Fully Analyzed` (or an external blocker such as a live-database-only object prevents verification while every repository file is `Fully Analyzed`, with that gap marked `[NEEDS INVESTIGATION]` / `[UNKNOWN]`). Then write adaptive deliverables from [reference.md](reference.md) §4 and §16 — skip with `N/A — not present in repository` when absent. Team-grade module sections ([reference.md](reference.md) §5), glossary §6, and onboarding §8 apply: write `getting-started.md`, `lifecycles.md`, `screens-catalog.md`, `jobs-catalog.md`, `reports-catalog.md`, and `change-playbooks.md`. Keep AI rules out of explanatory unified docs. Complement `docs/project-context/` without overwriting manual markers.

## Phase 11 — Independent Completeness and Correctness Audit

Run the comprehension self-test ([reference.md](reference.md) §9) into `comprehension-test.md` in Phase 11, after Phase 10 docs exist. Then run the independent auditor ([reference.md](reference.md) §15): compare inventory vs registries; find false completions, untraced entry points, unanalyzed middleware, routes without traces, business processes without implementation links, bad denominators, contradictions. The auditor may reopen work and downgrade statuses. Write multi-dimension `coverage-report.md` ([reference.md](reference.md) §11) and `final-audit.md`. Verify zero application source edits (`git status`). Never claim 100% understanding.

Finally write `docs/deep-analysis/project-understanding-report.md` ([reference.md](reference.md) §18): what was understood, every documentation file created or updated with a one-line description, multi-dimension coverage numbers (discovered/analyzed/traced/verified/unresolved) with denominators and sources, important claims with code/symbol/test evidence, and remaining gaps. Run that report's consistency checklist. Then paste a clear summary of it into the Cursor chat reply — a file alone is not done. Never say the project is fully understood merely because the scan finished or every template file exists.
