<!-- kit:mamdouh-engineering-kit -->

# Deep Project Intelligence Reference

Templates, status rules, reconciliation classifications, and coverage formulas for `deep-project-intelligence`.

## 1. Status Values (Files and Symbols)

Use only these seven explicit statuses:

1. `Not Started` — listed in scope before inventory inspection.
2. `Discovered` — found by `inventory.py` or symbol extraction; not yet opened and analyzed.
3. `Opened` — file has been read at least once; analysis not yet complete.
4. `Partially Analyzed` — some sections or symbols are traced, others remain open.
5. `Fully Analyzed` — every symbol, dependency, side effect, error path, and rule inside the file has been read and recorded with file evidence. Never assign from filename or declaration alone.
6. `Requires Further Investigation` — modified since previous checkpoint, ambiguous behavior, dynamic dispatch, or missing external dependency/live database.
7. `Excluded With Reason` — secret file (never read), binary/asset, oversized file, build/vendor directory, or explicitly out-of-scope file with a written reason.

### 1.1 Checkpoint and manual-registry recovery

Before setting any analyzed status (`Opened`, `Partially Analyzed`, `Fully Analyzed`), re-read the file's current content in this batch; never set it from an earlier read. After registry edits are saved, run `inventory.py` again without `--refresh`.

- **Non-manual registry:** to clear `Requires Further Investigation`, re-read the changed file, analyze the current content, then set the analyzed status, then run `inventory.py`.
- **Manual registry** (`<!-- deep-analysis:manual -->`): the tool keeps the old acknowledged hash. Set the row to `Requires Further Investigation`, run `inventory.py`, re-read the changed file, set the analyzed status, then run `inventory.py` again.

### 1.2 Phase map (9-phase → 0–11)

| Old | New |
| --- | --- |
| Step 0 inventory | Phase 0 |
| Phase 1 discovery + Phase 2 doc reading | Phase 0 verify + Phase 1 (profile + doc catalog) |
| Phase 3 codebase investigation | Phases 2–8 (architecture through security/tests/ops) |
| Phases 4–6 reconcile | Phase 9 |
| Phase 7 unified docs | Phase 10 |
| Phase 8 coverage + Phase 9 final audit / comprehension | Phase 11 |

## 2. Evidence and Reconciliation Labels

Every factual statement uses one evidence label:

- `[VERIFIED]` — opened the file and directly observed the behavior, signature, or configuration.
- `[INFERRED]` — supported by multiple opened files, with the remaining unconfirmed link stated.
- `[UNKNOWN]` — searched the repository (and sibling projects one parent level up when applicable) and found no source confirming it.
- `[NEEDS INVESTIGATION]` — requires a live database, runtime environment, external binary/package source, or human confirmation.

For important claims, also use the claim schema in §10 (`Discovered`, `Analyzed`, `Traced`, `Verified`, `Unknown`, `Needs Investigation`, `Potential Gap`, `Not Applicable`, and gated `Missing / Not Implemented`).

Every extracted knowledge item in reconciliation uses one classification:

- `Unique to <Source>` — present only in that documentation source and still meaningful/accurate or historically noted.
- `Shared` — stated consistently across multiple documentation sources.
- `Complementary` — different documentation sources describe non-conflicting parts of the same module or flow; combine both while citing both.
- `Conflicting` — documentation sources disagree with each other or with code; keep visible in `conflicts.md` until resolved by code evidence or explicit human confirmation.
- `Outdated` — refers to removed, renamed, or superseded behavior in the current codebase; retain as historical note only if useful, clearly marked outdated.
- `Missing from all sources` / `Discovered in source code` — behavior, rule, dependency, or risk present in implementation and absent from all prior documentation.

## 3. Deliverables Under `docs/deep-analysis/`

### 3.1 `source-inventory.md` and `file-analysis-registry.md` and `.checkpoint.json`

Initialized and incrementally updated by `inventory.py`. Add `<!-- deep-analysis:manual -->` at the top only if a human takes full manual ownership of a file.

`source-inventory.md` structure:

```markdown
# Source Inventory

## Documentation Sources
| Label | Path | Origin | File Count |
| --- | --- | --- | --- |

## Inventory by Category
| Category | Total Files | In-Scope | Excluded With Reason |
| --- | --- | --- | --- |

## Processing Status Summary
| Status | File Count |
| --- | --- |
```

`file-analysis-registry.md` structure (updated by the agent after every batch):

```markdown
# File Analysis Registry

| File Path | Project / Source | Category | Lines | Size (bytes) | Opened | Fully Processed | Symbols Extracted | Dependencies Discovered | Analysis Status | Remaining Work |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
```

### 3.2 `symbol-analysis-registry.md`

```markdown
# Symbol Analysis Registry

| Symbol ID | Symbol Name | Kind | File Path | Lines | Inputs | Outputs | Dependencies / Callees | DB & Side Effects | Analysis Status | Remaining Work |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
```

`Kind` uses factual types observed in code: `class`, `controller`, `endpoint`, `handler`, `service`, `repository`, `component`, `page`, `route`, `guard`, `store`, `table`, `view`, `procedure`, `function`, `trigger`, `migration`, `job`, `middleware`, `validator`, `config`, `interceptor`, `filter`, `pipe`, `provider`, `factory`.

Record relationship edges when known: `calls`, `implements`, `extends`, `imports`, `injects`, `registers`, `publishes`, `subscribes`, `reads`, `writes`, `validates`, `authorizes`, `depends on`.

### 3.3 `knowledge-catalog.md`

One atomic row or block per claim/rule/symbol/workflow extracted from every documentation file across all discovered or named sources:

```markdown
# Atomic Knowledge Catalog

## Documentation Sources Cataloged
- `<Source Label>`: `<path>` (`<count>` files read completely)

## Knowledge Items

| Claim ID | Source Label | Document & Section | Category | Atomic Claim / Rule | Named Code / DB Entities | Dependencies / Assumptions / Uncertainty |
| --- | --- | --- | --- | --- | --- | --- |
```

### 3.4 `execution-traces.md`

```markdown
# Execution Traces

## Trace <ID>: <Workflow or Entry Name>
- Evidence status: [VERIFIED | INFERRED | PARTIAL]
- Entry point: `<route / command / component / job>` (`<path:line>`)
- Call chain:
  1. `<file:symbol>` -> `<file:symbol>`
  2. ...
- Auth & tenancy / scope checks: `<paths or not found>`
- Transaction boundaries: `<unit of work / transaction scope or none observed>`
- Database operations: `<tables, procedures, queries with paths>`
- External effects & jobs: `<HTTP calls, queues, emails, files>`
- Error handling: `<exceptions, status codes, UI fallback>`
- Unresolved / unopened segments: `<none or exact gap>`
```

### 3.5 `database-analysis.md`

Must begin with an explicit scope declaration:
- State clearly whether analysis is based on SQL scripts, migrations, entity models, or ORM schemas only, and explicitly warn: **Live database was not connected; runtime-only objects, data, and live constraints not present in files remain `[UNKNOWN]` / `[NEEDS INVESTIGATION]`.**
- Sections: Tables & Columns (PK, FK, types, constraints, indexes), Views, Stored Procedures, Functions, Triggers, Migrations, Transaction Boundaries, Application Callers (traced back to code).

### 3.6 `frontend-analysis.md`

Sections: Detected Clients & Frameworks, Modules & Folder Ownership, Pages & Screens, Components, Routing & Navigation Guards, API Clients & HTTP Services, State Management, Forms & Validators, Interceptors & Error Handling, Auth & Permission Gates, UI-to-API-to-Backend-to-Database Mapping.

### 3.7 `backend-analysis.md`

Sections: Solutions / Manifests / Project References & Versions, Entry Points & Startup Pipeline, Middleware / Filters / Exception Handling / Logging, Dependency Injection Registrations, Controllers & Endpoints, Commands / Queries / Handlers / Services / Repositories, DTOs / Entities / Validators, Background Jobs & Scheduled Tasks, External Integrations, Authentication & Authorization, Per-Method Analysis (Inputs, Outputs, Dependencies, Business Rules, DB Operations, Side Effects, Error Handling, Callers/Callees).

### 3.8 `documentation-comparison.md`

Supports `0`, `1`, `2`, or `N` documentation sources:

```markdown
# Documentation Comparison

| Claim ID | Topic | Source A (`<label or N/A>`) | Source B (`<label or N/A>`) | Actual Implementation (Evidence) | Verdict | Notes |
| --- | --- | --- | --- | --- | --- | --- |
```

Verdict values: `Implemented`, `Partially Implemented`, `Outdated`, `Incorrect`, `Missing From Code`, `Impossible To Verify`, `Different Code Version`. When there is only 1 doc source, put `N/A (single doc source)` in Source B (or add extra columns for 3+ sources). When there are 0 doc sources, record `N/A (0 prior documentation sources)` and proceed to code discovery.

### 3.9 `codebase-validation.md`

Records implementation-level verification of architecture, DI/startup wiring, cross-project calls (including sibling projects one parent level up), client-to-host bindings (with public service URLs only, never secrets), and duplicate/backup folder resolution.

### 3.10 `gap-analysis.md`

Documents implementation knowledge missing from ALL prior documentation sources: undocumented execution paths, hidden dependencies, business rules, DB side effects, auth behavior, transaction boundaries, job interactions, FE/BE contract behavior, error handling, config dependencies, and architectural risks — each citing exact opened files.

### 3.11 `conflicts.md`

```markdown
# Conflicts Register

| Conflict ID | Topic | Source Statements | Actual Code Evidence | Status | Resolution / Confirmation Needed |
| --- | --- | --- | --- | --- | --- |
```

Status: `Resolved By Code Evidence` or `Unresolved — Needs Human Confirmation`. Never delete or hide an unresolved conflict.

### 3.12 `traceability-matrix.md`

```markdown
# Traceability Matrix

| Item ID | Knowledge / Rule | Doc Source(s) | Frontend Screen / Route | Backend Endpoint / Handler | Database Object / Procedure | Test Coverage | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
```

### 3.13 `coverage-report.md`

Must include all ten separate metrics without altering denominators:

1. **Documentation Preservation (one section per source; target >= 95% of unique meaningful items)**:
   - `Preserved Unique Meaningful Items / Total Unique Meaningful Items in <Source>`.
   - State `N/A` only when that source does not exist (`0` or `1` source repo). Never drop valid items to raise the percentage.
2. **Actual Codebase File Coverage**:
   - `Fully Analyzed in-scope files / (Total discovered files - Excluded With Reason)`.
3. **Symbol Analysis Coverage**:
   - `Fully Analyzed symbols / Total discovered important symbols`.
4. **Business Workflow Coverage**:
   - `Complete end-to-end traced workflows / Discovered entry workflows`.
5. **Database Analysis Coverage**:
   - `Analyzed database artifacts / Discovered database artifacts` + explicit script-only vs live-DB note.
6. **Technical Verification Rate**:
   - `Claims verified against opened source / Total claims evaluated`.
7. **Unresolved Conflicts**: count and IDs from `conflicts.md`.
8. **Missing Information**: list of `[UNKNOWN]` and `[NEEDS INVESTIGATION]` items.
9. **Excluded Files and Reasons**: exact counts and reasons from `file-analysis-registry.md` / `source-inventory.md`.
10. **Honest Completion Status**: never report `100%` file or symbol coverage unless every in-scope file and important symbol is `Fully Analyzed` and verified. That coverage metric is separate from comprehension understanding, which never claims `100%`.

Also report the multi-dimension table in §11. Do not collapse dimensions into one misleading overall percentage.

### 3.14 `final-audit.md`

Independent verification checklist confirming:
- [ ] Every original documentation file across all sources is accounted for (and unmodified).
- [ ] Every discovered file has an explicit status in `file-analysis-registry.md`.
- [ ] Every important discovered symbol has an explicit status in `symbol-analysis-registry.md`.
- [ ] Important workflows have complete execution traces in `execution-traces.md`.
- [ ] Claims in `docs/unified/` cite verified code or explicit uncertainty labels.
- [ ] Unique/complementary knowledge preservation >= 95% per source (or blocker stated).
- [ ] All unresolved conflicts remain visible in `conflicts.md`.
- [ ] Cross-references between `docs/unified/`, `docs/deep-analysis/`, and `docs/project-context/` (when present) resolve cleanly.
- [ ] Zero application source files modified (`git status` / checksum check).
- [ ] `docs/unified/glossary-and-status-catalog.md` covers every enum, status, and permission group found in code (§6), or states the search that found none.
- [ ] `docs/deep-analysis/history-evidence.md` exists, or states why there is no git history (§7).
- [ ] `docs/unified/getting-started.md` cites the file each command came from, and no command was run to produce it (§8).
- [ ] `docs/deep-analysis/comprehension-test.md` states the first-pass score, the final-pass score, and the remaining `Not documented` items (§9). The audit does not say `100%` understanding.
- [ ] Independent auditor (§15) ran, recorded reopen/downgrade actions, and left unresolved items in `unresolved-investigation-register.md`.
- [ ] Multi-dimension coverage (§11) lists every dimension with an explicit denominator.
- [ ] `docs/deep-analysis/project-understanding-report.md` exists, passes §18 consistency checks, and a Cursor chat summary was required.

## 4. Deliverables Under `docs/unified/`

Organize by project concepts, not by copying prior documentation folder trees. Keep AI operational rules (`.cursor/rules/`, `AGENTS.md`) out of explanatory project documentation:

- `docs/unified/README.md` — System map, reading order, evidence/uncertainty legend, and link to `docs/deep-analysis/coverage-report.md`.
- `docs/unified/system-architecture.md`
- `docs/unified/backend-architecture.md`
- `docs/unified/frontend-architecture.md`
- `docs/unified/database-architecture.md`
- `docs/unified/modules/<module-name>.md` — One file per business module discovered in the repository.
- `docs/unified/api-reference.md`
- `docs/unified/business-rules.md`
- `docs/unified/workflows.md`
- `docs/unified/integrations.md`
- `docs/unified/security-and-permissions.md`
- `docs/unified/configuration.md`
- `docs/unified/infrastructure-and-runtime.md`
- `docs/unified/development-conventions.md`
- `docs/unified/technical-risks.md`
- `docs/unified/troubleshooting.md`
- `docs/unified/glossary-and-status-catalog.md` (§6)
- `docs/unified/getting-started.md`, `lifecycles.md`, `screens-catalog.md`, `jobs-catalog.md`, `reports-catalog.md`, `change-playbooks.md` (§8)
- Adaptive deep-analysis companions listed in §16 (`project-profile.md`, `application-lifecycle.md`, `middleware-registry.md`, business catalogs, evidence registry, unresolved register) when applicable

Skip or mark `N/A — not present in repository` for layers the target repository does not contain (for example, a CLI library with no frontend).

## 5. Team-Grade Documentation Standard

The bar: a new developer who reads only `docs/unified/` can answer what a senior on the team would answer, and the documents say where they are unsure. Prose that describes behavior without a file reference does not meet it. "Handles X" is not an answer; say how, with the file.

Every `docs/unified/modules/<name>.md` has these nine sections. Each statement cites `path:line` or is `[UNKNOWN]` with the search terms:

1. **Purpose in business terms**, using the words in `glossary-and-status-catalog.md`.
2. **Entry points**: each screen, route, job, or command, then its handler, then the data it touches.
3. **Data owned**: tables, entities, or stores this module writes, and which other modules read or write them.
4. **Business rules as implemented**: calculation order, rounding, inclusive or exclusive tax and discount, null branches, permission checks, status guards, and immutability after posting. Write what the code does, not the textbook rule.
5. **Side effects**: ledger, stock, audit, outbox, cache, notifications, files, offline sync records.
6. **Failure and edge cases**: validation errors, concurrency, partial failure, retries, empty inputs.
7. **Dependents**: callers, and what breaks if this module changes.
8. **Tests**: the tests that cover it and the command to run them, or `no test found` with the search terms.
9. **Known pitfalls and history**: reverts, repeated fixes, and fragile areas from §7, labeled `[INFERRED]`.

If the repository has no such thing for a section, write `N/A — not present in repository`. Do not delete the heading.

## 6. Domain Language and Status Catalog

The words the business uses live in the code. Extract them before writing prose. Search for:

- enums, constants, and lookup or seed data files;
- status columns and `CHECK` constraints;
- validation messages and exception text;
- UI strings and localization or resource files, in every language present;
- report titles, menu and route titles;
- role, policy, and permission names;
- error codes.

Write `docs/unified/glossary-and-status-catalog.md` with three tables:

| Table | Columns |
| --- | --- |
| Terms | term exactly as in code (each language), meaning from the code context, where defined, top three places used, evidence label |
| Status and enum values | value, label per language, transitions into and out of it, who sets it, file |
| Permissions | name, where it is checked, what it gates |

Rules: do not translate or invent a meaning. If the files do not give it, write `[UNKNOWN]`. For lookup rows that hold personal or secret data, record the column names and the row count only. Do not copy passwords, tokens, keys, or connection strings.

## 7. History Evidence

Why-knowledge lives in history. Use read-only git commands only. Never run `git checkout`, `reset`, `stash`, `clean`, `commit`, `push`, or any command that changes the working tree, the index, or a branch.

```bash
git log --oneline --no-merges -n 300
git log --since="12 months ago" --name-only --pretty=format: | sort | uniq -c | sort -rn | head -40
git log --follow --oneline -n 20 -- <file>
git show --stat <sha>
```

For each of the 20 most-changed files and each module, read the commit messages for that file. Open `git show --stat` for the three commits whose messages mention fix, bug, hotfix, rule, revert, or why. Write `docs/deep-analysis/history-evidence.md`:

| File or module | Change count | Commit (7 chars) | Message | What it implies | Label |
| --- | --- | --- | --- | --- | --- |

Every row is `[INFERRED]`: a commit message states intent, and the code stays the authority. Reverts and repeated fixes in one area become "Known pitfalls" in the module document. Do not record author emails, names, secrets, or personal data. If the directory is not a git repository, or the clone is shallow, write that in the file and skip the rows you cannot read.

## 8. Onboarding Deliverables

Write these under `docs/unified/` after the module documents. Each is `N/A — not present in repository` when the repository has none of that thing.

- `getting-started.md`: prerequisites, configuration variable names (never secret values), how to build and run each project, how to run the tests, how to run database scripts, and a first-day reading order. Copy each command from the file that holds it (README, CI, Docker, package scripts, Makefile) and cite that file. Do not run install, build, migration, or start commands to write this document. A command that no file holds is `[NEEDS INVESTIGATION]`.
- `lifecycles.md`: one state machine per document or entity that has statuses (use §6). Per transition: trigger, endpoint or procedure with file, who may do it, what changes (stock, ledger, totals), and what is immutable afterward. A Mermaid `stateDiagram-v2` is allowed.
- `screens-catalog.md`: one row per route or screen: component file, API calls it makes, permission, backend handler, tables touched. Built from `frontend-analysis.md`.
- `jobs-catalog.md`: scheduled and background jobs, queue consumers, and triggers: schedule, entry file, data read and written, failure behavior.
- `reports-catalog.md`: each report or export: name in every language, where it is triggered, data source (query or procedure), parameters, permission.
- `change-playbooks.md`: for each recurring change type that exists in the repository (for example add an endpoint, a screen, a column with its migration, a permission, a report, a job, a localized string, an offline-synced entity): the files touched in order, an existing example to copy (cited), the check to run, and the pitfalls. A playbook needs two existing examples in the repository, both cited. With one example, mark it `[INFERRED]`.

## 9. Comprehension Self-Test

Purpose: measure whether the documents alone carry the understanding. Write `docs/deep-analysis/comprehension-test.md` in Phase 11, after Phase 10 docs exist.

1. **Build the question set from the registries, not from memory.** At least 2 questions per module, 1 per workflow, 1 per status or enum group, 1 per integration, 1 per permission group, and 5 about the most-changed files from §7, and at least 25 overall. Each question must have an answer that exists in the code.
2. **Do not pick easy questions.** At least 40% are `What-if` or trace questions that cross two or more projects or layers. Categories: `Where` (which file owns X), `How` (trace a flow), `Why` (rule or history), `What-if` (what breaks if Y changes), `Setup` (how to run).
3. **Answer from `docs/unified/` only.** Cite the document and section. If the documents do not hold the answer, grade it `Not documented`. Do not open code to answer.
4. **Verify each answer against code.** Open the files. Grade: `Correct`, `Partly correct`, `Wrong`, or `Not documented`.
5. **Fix every grade that is not `Correct`.** Edit the document from the code, or mark `[UNKNOWN]` with the search terms. Log the fix next to the question.
6. **Re-ask with a fresh set.** At least 10 new questions per failed area. Never reuse a question. Grade again. Repeat until a fresh set is at least 90% `Correct` with no `Wrong`, or record the blocker.
7. **Report the measured score.** Template:

```markdown
# Comprehension Test

| # | Category | Question | Answer from docs (doc §) | Code evidence | Grade | Fix |
| --- | --- | --- | --- | --- | --- | --- |

## Scores
- First pass: <correct>/<total> (<percent>)
- Final pass (fresh set): <correct>/<total> (<percent>)
- Remaining `Not documented` or `[UNKNOWN]` items: <list>
```

State the first-pass score even when it is low. Never write `100%` understanding. The score measures this question set, not the whole repository.

## 10. Evidence Claim Schema

Every important conclusion uses this structure in `evidence-registry.md` (or inline when a registry row is impractical):

| Field | Rule |
| --- | --- |
| Claim | One sentence; no invented facts |
| Evidence paths | Files opened; no fabricated line numbers |
| Relevant symbols | From `symbol-analysis-registry.md` when applicable |
| Supporting code or configuration | Cite path; secrets by key name only |
| Tests or runtime observations | Real tests/logs only; absence is not proof |
| Reasoning | Why the evidence supports the claim |
| Confidence | `high` / `medium` / `low` with reason |
| Verification status | One of the statuses below |

Statuses:

- `Discovered` — existence identified.
- `Analyzed` — content investigated.
- `Traced` — relationships or execution path reconstructed.
- `Verified` — claim supported by appropriate verification evidence.
- `Unknown` — insufficient evidence.
- `Needs Investigation` — specific unresolved investigation.
- `Potential Gap` — plausible issue not yet established.
- `Not Applicable` — dimension does not apply, with justification.
- `Missing / Not Implemented` — only when (1) a clear requirement or justified expected behavior exists, (2) the relevant scope was searched, (3) search method and evidence are recorded, and (4) no implementation was found.

Never convert absence of evidence into evidence of absence. Never fabricate symbols, tests, or runtime behavior.

## 11. Multi-Dimension Coverage

Track coverage independently. Each row needs an explicit, stable denominator:

| Dimension | Numerator idea | Denominator idea |
| --- | --- | --- |
| File | Fully Analyzed in-scope files | In-scope discovered files |
| Symbol | Fully Analyzed important symbols | Discovered important symbols |
| Architecture | Boundaries/modules traced with evidence | Discovered deployable projects / major modules |
| Runtime flow | Traced entry flows | Discovered in-scope entry points |
| Middleware/framework | Components with registration+scope traced | Discovered middleware/guards/filters/hooks |
| Dependency | Important edges recorded | Important edges discovered |
| Database | Analyzed DB artifacts | Discovered DB artifacts in repo |
| API and integration | Contracts documented with failure notes | Discovered APIs/integrations |
| Security | Boundaries analyzed | Discovered authz/authn/permission checkpoints |
| Business process | Processes with business-to-code links | Discovered important processes |
| Business rule | Rules with implementation links | Discovered important rules |
| Testing | Behaviors with confirming tests | Important behaviors claimed |
| Operations | Ops concerns documented | Discovered deploy/CI/worker/config surfaces |
| Evidence | Claims with complete §10 rows | Important claims stated |

Distinguish Discovered / Analyzed / Traced / Verified / Excluded / Unreadable / Pending / Unknown. Do not count an opened file as analyzed. Do not count an analyzed symbol as a verified execution flow. Do not silently exclude difficult areas. Do not publish one overall percentage that hides a weak critical dimension.

## 12. Middleware and Framework Component Registry

Write `docs/deep-analysis/middleware-registry.md` when the stack has middleware-like components. For each component answer:

1. Where is it defined?
2. Where is it registered?
3. What is its actual registration order?
4. Is it global, module-level, controller-level, route-level, or conditional?
5. Under which conditions does it execute?
6. What inputs does it receive?
7. What context does it create or modify?
8. Does it call the next component?
9. Can it short-circuit execution?
10. How does it handle exceptions?
11. What happens when it fails?
12. Which components depend on it?
13. Which routes or workflows are affected?
14. Are there bypasses or exceptions?
15. What tests or runtime evidence confirm its behavior?

Do not document a component as globally applied merely because it exists. Trace registration to effective scope. If the repository has no such layer, write `N/A — not present in repository`.

## 13. Runtime Execution Trace Template

For each important flow in `execution-traces.md`:

```markdown
### <Flow name>
- Entry point: <path/symbol>
- Sequence: Entry → Middleware/Guards → Routing → Handler → Services → Domain → Data Access → DB/External → Response
  (adapt labels to the actual framework; do not invent hops)
- Conditional branches / async / retries / transactions: <evidence or N/A>
- Error propagation / compensation: <evidence or Unknown>
- Evidence: <paths>
- Status: Discovered | Analyzed | Traced | Verified | Needs Investigation
```

Never invent an execution sequence that evidence does not support. Untraced in-scope entry points stay in `unresolved-investigation-register.md` and block Phase 10 completion.

## 14. Business-to-Code Traceability

For each important business process or rule:

| Field | Content |
| --- | --- |
| Business objective | From code/docs evidence only |
| Trigger | Event, UI, API, job, schedule |
| Actors and permissions | Roles/policies cited |
| Preconditions | As implemented |
| Main workflow | Steps with file evidence |
| Decision points / rules | Calculation order, guards, immutability |
| Data read / written | Entities, tables, stores |
| State transitions | From status catalogs |
| Financial or operational impact | Only if evidenced |
| External dependencies | Integrations cited |
| Failure and recovery | As implemented |
| APIs / UI / symbols | Links |
| Tests | Tests that actually assert this behavior, or `no test found` with search terms |
| Evidence status | §10 status |

Do not invent business requirements. Frontend/backend disagreements are recorded as conflicts or Potential Gaps, not silently “fixed.”

## 15. Independent Auditor (Phase 11)

The auditor does not trust the analysis pass. It must attempt to find what was missed:

- Compare inventory with analysis registries.
- Detect files marked complete without adequate evidence.
- Identify untraced entry points and registered middleware not analyzed for scope/order.
- Identify routes without execution traces.
- Identify business processes without implementation links.
- Identify database operations without data-impact notes.
- Identify integrations without failure behavior.
- Identify security boundaries without analysis.
- Identify tests not connected to behavior.
- Detect contradictions across documents.
- Verify coverage denominators (§11).
- Check that documentation claims do not exceed evidence.

The auditor may reopen investigation and downgrade an incorrect completion status (`Fully Analyzed` → `Partially Analyzed` or `Requires Further Investigation`). Record every reopen/downgrade in `final-audit.md` and leave remaining gaps in `unresolved-investigation-register.md`.

## 16. Adaptive Deliverables and Project Profile

Produce only what applies. Missing dimensions are `N/A — not present in repository` with justification, not empty inventions.

Minimum when applicable (paths under `docs/deep-analysis/` unless noted):

- `project-profile.md` — type, domain, languages, frameworks, runtimes, package managers, build, deploy model, databases, services, FE/BE boundaries, architecture style, selected adapter(s)
- `application-lifecycle.md` — startup/shutdown order with evidence
- `middleware-registry.md` — §12
- Strengthened `execution-traces.md` — §13
- `database-analysis.md`, integration notes, jobs/events
- Business domain / process / rules catalogs and business-to-code matrix (§14) under `docs/unified/` or deep-analysis as fits the repo
- Security, testing map, operations/deployment, configuration reference (secret names only)
- `evidence-registry.md`, `coverage-report.md` (§11), `unresolved-investigation-register.md`, `final-audit.md` (§15), `project-understanding-report.md` (§18)
- Team-grade unified module docs and onboarding (§5–§8)
- `docs/project-context/` remains the navigation layer, not a substitute for deep analysis

## 17. Framework Adapter Selection

After Phase 1 classification, open the matching file(s) under `adapters/`:

| Evidence | Adapter file |
| --- | --- |
| ASP.NET / Host / Startup / Program.cs middleware | `adapters/aspnet-core.md` |
| NestJS modules/guards/interceptors | `adapters/nestjs.md` |
| Laravel providers/middleware/policies | `adapters/laravel.md` |
| Django settings/urls/middleware | `adapters/django.md` |
| FastAPI/ASGI dependencies/routers | `adapters/fastapi.md` |
| Spring ApplicationContext/security filter chain | `adapters/spring.md` |
| Flutter widgets/navigation/platform channels | `adapters/flutter.md` |
| React or Next.js app router/middleware | `adapters/react-nextjs.md` |
| Go main/handlers/middleware chains | `adapters/go.md` |
| Unknown or mixed without a clear primary stack | `adapters/generic.md` |

Multiple adapters may apply in a monorepo. Adapters list investigation starting points only; code evidence still wins.

## 18. Developer proof report (`project-understanding-report.md`)

After Phase 11 audit artifacts exist, write `docs/deep-analysis/project-understanding-report.md`. Then paste a clear summary of that report into the Cursor chat reply. A file alone is not done.

### 18.1 Required sections

```markdown
# Project Understanding Report

## What this command understood
- Project profile summary (from `project-profile.md`): …
- Architecture / boundaries actually reconstructed (with evidence): …
- Lifecycle and middleware scope actually traced: …
- Runtime flows actually traced: …
- Business processes / rules linked to code: …
- What was only discovered or inferred (not verified): …

## Documentation created or updated
| Path | Created or updated | What it contains (one sentence) | Exists on disk? |
| --- | --- | --- | --- |

Include every file under `docs/deep-analysis/` and `docs/unified/` this run created or updated, plus any `docs/project-context/` links touched.

## Coverage (numbers)
| Dimension | Discovered | Analyzed | Traced | Verified | Unresolved | Denominator | Denominator source |
| --- | --- | --- | --- | --- | --- | --- | --- |

Use the dimensions from §11. Pull counts from `file-analysis-registry.md`, `symbol-analysis-registry.md`, `execution-traces.md`, `middleware-registry.md`, `coverage-report.md`, and `unresolved-investigation-register.md`. Empty cells are not allowed: use `0` or `N/A` with reason.

## Important claims and evidence
| Claim | Code / config paths | Symbols | Tests | Status |
| --- | --- | --- | --- | --- |

## Still not understood or not verified
| Item | Why | Label |
| --- | --- | --- |

## Fact checklist (§21.12)
| Fact row (sales / inventory / finance / org / mobile / AI / root) | Status | Citation or Not opened |
| --- | --- | --- |
| … | Body-traced / Not opened | `path:symbol:lines` or search note |

## Topic coverage (§21.12 Done bar)
| Layer | Covered | Partial | Missing | Notes |
| --- | --- | --- | --- | --- |
| A — Document ops | n | n | n | Partial = named without full steps/effects |
| B — Daily map (screens / read routes / SQL catalog / tool names) | n | n | n | |
| C — Root stack | n | n | n | |

Pass 2 sales-sibling volume does **not** clear empty Pass 1 rows. Layer A alone is not done. File/word count is not the metric.

## Consistency check
- [ ] Every path in the documentation table exists on disk (or is explicitly `N/A — not present in repository`).
- [ ] No row claims Traced/Verified without matching registry or trace evidence.
- [ ] Coverage denominators match the cited sources (do not invent totals).
- [ ] This report does **not** say the project is fully understood, 100% understood, or that finishing the scan equals complete understanding.
- [ ] Independent auditor reopen/downgrade actions (if any) are reflected in the coverage and gaps sections.
- [ ] §21.12 Fact checklist + Topic coverage tables are present; Pass 2 siblings were not projected while benchmark-catalog Pass 1 rows that exist in evidence stayed empty.
```

### 18.2 Rules

- Count only what this run actually did.
- Creating every template file is not proof of understanding.
- Never write that the project is fully understood merely because the scan finished or every template file exists.
- Fact completeness (§21.12) beats Module Pack file count and word count from extra families.
- The Cursor chat summary must answer: what entered scope, what was actually analyzed, which docs were written, which evidence supports the main claims, what remains open, and how many §21.12 checklist rows are Body-traced vs Not opened.

## 19. Knowledge State (`project_state.py`) — I1

Optional additive machine state for Project Intelligence v2. Compatible full deep runs do **not** require it.

### 19.1 Init

```bash
python3 …/deep-project-intelligence/project_state.py init .
```

Creates `<repo>/docs/deep-analysis/state/` with `run.json`, `id_sequences.json` (nested `sequences`), `claims.json`, `evidence.json`, `claim_deps.json`, `fingerprints.json`, `aliases.json`, `verifications.json` (I2), and README. Kit docs: [state-templates/](state-templates/).

### 19.2 Authority and projection

- JSON state is the source of truth when present.
- `project` always writes `knowledge-claims.md` with `<!-- deep-analysis:projected-from-state -->`.
- Overwrite `evidence-registry.md` only if absent or already projected; preserve unmarked or `<!-- deep-analysis:manual -->` files and write `evidence-registry.projected.md` instead (with a warning).
- Never overwrite `knowledge-catalog.md`.

### 19.3 Lock, corrupt, IDs

- Writers take `.write.lock` via exclusive create (`O_CREAT|O_EXCL`).
- Default behavior waits/retries while a live holder owns the lock (serializes concurrent writers). Set `PROJECT_STATE_LOCK_WAIT=0` for fail-fast contention (tests / explicit probe).
- Stale locks (dead PID or TTL 6h) require `unlock --force`.
- Invalid JSON / schema-invalid stores are quarantined as `*.corrupt.<timestamp>.json`; use `repair --store <name> --yes` (quarantines kept).
- Claim IDs are monotonic `CLM-0001` via `sequences.CLM`. `add-claim` allocates and inserts under the same lock.

### 19.4 Deferred

Supervised investigation queue, gap engine, benchmark engine, and `import-catalog` are **not** I1/I2. Verification & freshness: §20.

## 20. Verification & Freshness (`project_state.py`) — I2

Optional. Compatible full deep runs do **not** require these commands.

### 20.1 Evidence

```bash
python3 …/project_state.py add-evidence . --path src/Foo.cs --supports CLM-0001 --symbol Foo.Save --layer backend
```

Records fingerprints (`content_fingerprint`, `path_fingerprint`), links claims, updates `claim_deps.json` under one lock.

### 20.2 Freshness (live hashes)

```bash
python3 …/project_state.py check-freshness .
python3 …/project_state.py check-freshness . --write-report   # optional state/freshness_report.json
```

- Primary check: **live file hashes** of evidence paths. Checkpoint sync (`--sync-checkpoint`) is optional supplement only.
- Changed → evidence `content_changed`; missing → `path_missing`.
- Only claims linked via evidence / `claim_deps` are marked; unrelated claims stay fresh.
- Previously `verified` / `partially_verified` → claim `verification_status=stale` and `freshness=stale` (**not** `rejected`).
- Rename heuristic (`candidate_moves`) is **off** by default.
- Never auto-promotes to `verified`.

### 20.3 Independent verification

```bash
python3 …/project_state.py write-verifier-pack . --claim CLM-0001
python3 …/project_state.py record-verification . --claim CLM-0001 --result verified \
  --rationale "…" --reinspected-paths "src/Foo.cs"
```

- Pack dirs: `state/verifier_packs/VERPACK-CLM-####-<UTC>/` (timestamp; does **not** consume `VER` sequence).
- Pack includes allowlist + forbidden (benchmark requirements / reconciliation / investigator notes); omits investigator conclusions and expected answers.
- Only `record-verification` may set `verified` | `partially_verified` | `rejected` | `conflicted`.
- Role brief: [roles/verification.md](roles/verification.md).
- **Isolation honesty:** Python enforces pack contents, forbidden-path refusal on `record-verification`, and live/fingerprint gates for `verified`/`partially_verified`. Fresh Task isolation, not opening FORBIDDEN files, and not inheriting investigator chat are **agent/orchestrator responsibilities** (best-effort). See completion report isolation matrix. Design §9 limitations still apply.

### 20.4 Migration

```bash
python3 …/project_state.py migrate-i2 .
```

Creates missing `verifications.json`; backfills evidence I2 default fields without deleting rows or wiping claims.

### 20.5 Still deferred

Investigation queue (I3), gap engine (I4), benchmark (I5), scenario harness (I6+). Operation-First Intelligence is an **instructional** DPI mode (§21); it does not add Python tracing engines.

## 21. Operation-First Intelligence

**Default** understanding mode for Deep Project Intelligence. Product terms only: Operation-First Intelligence, Operation Investigation Loop, Operation Backlog, Operation Execution Trace, Investigation Context, Business Impact Prioritization.

Success criterion: same depth as a continuous Principal-Architect investigation prompt — understand first, document second — without staged user gates. See `docs/architecture/understanding-first-freeze.md`.

### 21.1 Activation

- **Default** whenever the user runs Deep Project Intelligence / asks to understand the project / names `operation_first` or Operation-First Intelligence.
- **`full`** only when the user explicitly asks for `full`, a Phases 0–11 documentation campaign, or file-coverage reconciliation.
- `/project-intelligence` is unaffected.

### 21.2 How it differs from `full`

| | `operation_first` (default) | `full` (opt-in) |
| --- | --- | --- |
| Primary driver | Selected critical operations + Operation Investigation Loop | Phase order + file/symbol coverage |
| Phase 10 gate | Selected operations meet §21.5 predicate; list out-of-scope areas; unified docs may be partial | In-scope files `Fully Analyzed` |
| File batches | After operations; only close gaps for operation dependencies | Large middle phase |
| Continuity | Operation Backlog + checkpoints; I1/I2 optional helpers | Checkpoint + registries |

### 21.3 Operation Backlog (`docs/deep-analysis/operation-backlog.md`)

Create under the **target** repository. Kit ships the empty template at [state-templates/operation-backlog.template.md](state-templates/operation-backlog.template.md). Preserve `<!-- deep-analysis:manual -->` if present; otherwise the agent maintains the file as generated investigation state.

Required columns / fields:

| Field | Content |
| --- | --- |
| Operation ID | Stable id, e.g. `OP-SALES-POST` |
| Name | Business operation name |
| Business domain | Module/domain |
| Priority | critical / high / medium / low |
| Selection status | candidate / selected / deferred / rejected (`selected` = in the active investigation set; agent may auto-select) |
| Investigation status | `not_started` \| `in_progress` \| `partially_investigated` \| `investigated` \| `blocked` |
| Scope | Current investigation scope notes |
| Dimensions done | Subset of §21.4 dimensions completed |
| Unresolved questions | Open links |
| Claim IDs | I1 `CLM-####` references only (no duplicated claim bodies) |
| Evidence IDs | I1 `EVD-####` references only |
| Related operations | Other `OP-*` ids |
| Last checkpoint | UTC timestamp + summary |
| Next action | Concrete next investigation step |
| Blockers | Limitations (live DB, missing source, etc.) |

Do not store full claim/evidence/fingerprint/verification payloads in the backlog — reference I1/I2 state IDs.

### 21.4 Investigation dimensions (Operation Investigation Loop)

For each selected operation, assess independently:

1. Frontend path (screen, action, client call)  
2. API path (route, controller)  
3. Authorization path (middleware/authn/authz on the path)  
4. Backend execution path (services, facades, repositories, shared logic)  
5. Database reads/writes (tables, SPs, triggers, transactions)  
6. Background processing (jobs, queues, schedules)  
7. Integration effects  
8. Inventory effects  
9. Accounting / financial effects  
10. Error and recovery behavior  
11. Cross-module dependencies  
12. Validation / business rules on the path  

Never mark a dimension complete from filenames or class names alone. Never treat static registration as verified runtime without path evidence. Unknown stays unknown.

### 21.5 Operation completion predicate

Status may become `investigated` only when:

1. An Operation Execution Trace exists in `execution-traces.md` with file:symbol evidence and no invented hops (§13).  
2. Sync vs async/job boundary is explicit (or UNKNOWN with search terms).  
3. DB writes/SPs named or UNKNOWN with search terms.  
4. Authz/tenancy on path named or absent-with-search.  
5. Error/rollback/retry/recovery at least partially traced or documented absence.  
6. Related modules listed.  
7. High-risk checklist considered: financial calculations, transactions, authentication, authorization, multi-tenancy, data deletion, inventory and balances, integrations, offline synchronization, backward compatibility.  
8. Unresolved segments listed in `unresolved-investigation-register.md` when applicable.  
9. Backlog dimensions in §21.4 are each `done`, `unknown`, or `blocked` — never silently skipped.  
10. **Subtype / override bodies** that the path calls were opened (or listed `Not opened` with symbol names). Never mark inventory/delete/posting behavior `investigated` from a base class alone when a subtype override exists.  
11. **Invocation vs enforcement:** if a validator or middleware returns a `Result`/status, record whether the caller checks it or discards it. Awaiting alone is not enforcement.  
12. **Idempotency / duplicate-submit middleware** on the path: protected routes and key lifecycle (register, conflict, delete-on-failure) named or explicitly absent-with-search. Document **only** the predicate in the opened middleware file for **this** tree — do not copy route helpers or path lists from another checkout or older docs.  
13. For document modules: **create and delete/void** (or documented absence of delete) both assessed when both entry points exist in evidence.  
14. **Facade / job honesty:** if a method only schedules a job, say it schedules; do not write “updates balance/ledger” until the job/`Execute` or the method that writes the store columns is opened.  
15. **Multi-`SaveChanges` / partial commit:** when a workflow calls save (or posts) more than once, document each boundary and what remains committed if a later step fails (e.g. stocktaking close that marks complete then creates shortage/overflow).  
16. **Posting overrides:** open `AutomaticPosting` (or equivalent) for that document type before claiming Hangfire vs in-request GL.  
17. **Orphan procedures:** for delete/balance/posting areas, search SQL scripts for related procedures; if a procedure reverses stock/dealer and has **no** C# caller, record it as unused-from-API (with script path) — do not imply the UI delete runs it.  
18. **Validator bugs in opened code:** shadowed locals, empty `if (...);`, or returns that ignore the comparison — record as verified code behavior when seen.  
19. **Edit after create/delete:** when create and delete for a document family are `investigated` and an edit/update handler exists in evidence, keep edit on the backlog as critical/high until investigated or explicitly deferred with reason.  
20. **Deployable apps as modules:** Mobile, AI, offline worker, reporting, or similar separate projects get their own Module Pack (or an explicit out-of-scope README) — do not only scatter their routes inside Sales/Purchase notes.  
21. **Organization / identity ops:** when branch, user, company, login, password-change, fiscal year, locked period, tickets, favorites, or posting-license flags exist in evidence, open create/edit/delete (or document absence) — login-token alone does not complete the Organization module.  
22. **Host bootstrap:** when documenting backend architecture or Organization/Integrations, open Program/Startup (or equivalent): CORS, SignalR/backplane, integration HttpClients, hosted/startup tasks, configuration **key names** (never secret values).  
23. **AI conversation path:** when an AI chat module exists, open the stream/send handler (length reject, capabilities shortcut, stream shape, transcript persist-on-failure, busy/timeout) — capabilities GET alone is not module completion.  
24. **Document create validation depth:** for investigated create paths, record discount/credit/stock gates and line-cost freeze rules from opened validators; record empty-statement / compare bugs when present (ties to item 18).  
25. **Finance beyond cash vouchers:** when chart-of-accounts, treasury/bank/payment-method, income/expense items, voucher edit-without-repost, auto account create, purchase-order cash payment, or unpost clearing journal number (without deleting the voucher) exist in evidence, keep them on the backlog until investigated or explicitly `Not opened`.  
26. **Mobile beyond one transaction type:** when Mobile exposes batch invoices, collections, or customer APIs beside item-invoice create, each family is its own backlog item (or Not opened with reason).  
27. **Screen map for opened paths:** in Module Pack `API_AND_UI.md`, every investigated write/read path that has a UI cites Vue (or client) route/file, permission name, and controller/action — not route strings alone.  
28. **Three-tier evidence labels (mandatory in Coverage):** every Module Pack `README` and `WORKFLOWS` Coverage block uses exactly **Body-traced** (method body opened; cite `path` + symbol + line range), **Call-site only** (invocation seen; callee body not opened — never narrate the callee’s writes), and **Not opened** (named symbols/files that exist in evidence). Collapsing call-site into body-traced is a failed projection.  
29. **Numbered handler steps with citations:** for each Body-traced create/delete/edit, `WORKFLOWS.md` lists ordered steps from the opened `Handle`/override, each step tied to opened lines or an explicit “body after line N not opened.”  
30. **Partial-read honesty:** if a method was only grepped, declared, or read through line N, say so and leave the unread remainder `Not opened` — do not invent the rest of the method.  
31. **Named results/errors:** record concrete error/result identifiers returned by opened validators (e.g. insufficient balance, credit denied, no open safe) — not “validation fails.”  
32. **Post-save outcome:** when a try/catch after `Add`/`SaveChanges` logs and still returns success, or rolls back, document that outcome from the opened lines.  
33. **Sibling types stay unnamed as behavior:** files for other document types that were not opened are listed under Not opened; never describe them using a sibling override’s steps.  
34. **Legend on root architecture files:** `PROJECT_OVERVIEW` / architecture notes use Verified (opened this pass) / Unknown (not opened); config cited by **key name** only — never secret values.  
35. **Balance / inventory / delete effect contract (trust surface):** for every Body-traced create **and** delete (or void) of a stock- or dealer-moving document type, `WORKFLOWS.md` must answer explicitly — with Body-traced citations or `Not opened` — each of:  
    - **ItemStores / stock:** writes in-request / schedules job / no-op override (`Task.CompletedTask` or empty) / not on this path; include branch flags that gate history lines (e.g. immediate-update flags) and quantity sign when opened.  
    - **Dealer / customer-supplier balance:** same four-way answer; open job/`Execute` before claiming column writes.  
    - **GL / posting:** in-request post / scheduled posting job / not posted on this path; cite override.  
    - **Delete-specific:** posted-document guard; whether delete restores stock; whether dealer job still runs; source-line consumed-qty revert; serial cleanup — each from **this** type’s delete override, never from create or a sibling type.  
    A vague “updates balance on save/delete” without the four-way answer fails the predicate for that operation.  
36. **Document-type card before long prose:** each investigated stock/dealer family gets a short card at the top of `WORKFLOWS.md` (entry + effect grid for create/delete/edit) so a daily reader does not dig through numbered steps first.  
37. **Investigated gate = card + effect contract:** do **not** mark a stock/dealer operation `investigated` until the Document-type card and Effect contract for **create and delete** (or documented absence of delete) are filled from Body-traced code or explicit `Not opened` cells. Numbered steps alone are insufficient.  
38. **Document-type index:** `Documentation/Modules/README.md` includes a per-type index (module, family, create/delete/edit status, effect-card yes/no, link). Rows must not imply sibling types share behavior.  
39. **Change blast radius:** Module `INTEGRATION.md` includes an “If you change X” table for Body-traced shared facades/jobs with opened dependents.  
40. **Flags + named errors in DOMAIN:** Module `DOMAIN.md` tables for branch/tenant flags that gate stock/posting and named validation outcomes with file:lines.

`partially_investigated` when some dimensions remain open. `blocked` when an external blocker stops progress.

**Module-family rule:** when evidence shows multiple document-type handlers in one module (for example separate POS, restaurant, return, or concrete commands beside standard sales), each family is its own backlog item (or an explicit deferred/blocked row with reason). Tracing only the standard create path does **not** complete the module.

### 21.6 Candidate selection and Business Impact Prioritization

Generate candidates from repository evidence (entry points, posting/delete/balance symbols, job registrations, module boundaries, adapters). Prioritize by financial impact, inventory impact, transaction complexity, cross-module dependencies, shared services, background processing, external integrations, and business criticality. **Auto-select every major operation family found in evidence and proceed** — not a thin sample; list selections once in chat; do not block waiting for staged confirmation. Honor a user interrupt that narrows or expands the set. Prefer critical operations over minor utilities. **Auto-continue:** after each batch, immediately start the next critical/high item; do not ask the user to resume; do not end with a status-only reply while work remains. Do not declare the run complete or write final `Documentation/` while critical/high backlog items remain `not_started` / `in_progress` / `partially_investigated` unless externally blocked.

#### Depth before breadth

Select the full family set, but **investigate in two passes**. **Sibling sales volume does not replace spine depth:** writing POS/restaurant/sales-returns while inventory add/issue/scrap/transfer, purchase return/PO, finance **edits**, login/locked-period, or Mobile edit/delete stay unopened is a **failed** run — even if Module Pack file count or word count looks high.

| Pass | Investigate first (when present in evidence) | Then |
| --- | --- | --- |
| **1 — Depth spine** | **§21.12 checklists to completion** (sales + purchase + inventory-beyond-stocktaking + finance create/**edit**/delete + org auth/admin + Mobile matrix + AI stream/tools + root maps). Includes: standard sales create+delete depth; purchase create/**edit**/delete + posting; **purchase return, purchase order, add/issue orders, scrap settlement, warehouse transfer** (each own Document-type card — not “Not opened” while Pass 2 sales siblings are written); stocktaking close + balance equations; GL post/unpost detail; dealer/item balance jobs; finance masters **and** edit paths (collection/payment/allowance/income/expense/transfer) + income/expense lines/auto-account + PO payment + `HandleSourceTransactionId` body when present; Organization **login/auth**, password-change steps, locked period, fiscal-year **validation** (not lookup alone), support tickets, licensing/gl-status; branch/user create+edit depth; Mobile create **table of types** + edit + delete + bulk + display-balance flags; AI SendStream/SSE shape + tool **bodies** + monitor + provider retry/fallback; host connection keys + Register* + frontend stack + DB/proc map | Do **not** Body-trace or project Pass 2 until Pass 1 checklist rows that exist in evidence are `investigated` or externally `blocked` |
| **2 — Breadth families** | POS, restaurant, **sales** returns, concrete, quotations/orders/contracts/reservations/under-review, safe open/close, ZATCA/QR job **bodies**, offline queue, other integrations | **Only after** Pass 1 |

A run that documents many Pass 2 sales siblings while Pass 1 inventory/finance-edit/org-auth topics stay unopened is **not** complete — word count from extra sales families does not raise topic coverage.

#### Pass 2 parallelism

After Pass 1 depth spine items that exist in evidence are `investigated` or externally `blocked` **and** every applicable §21.12 checklist (not sales alone) is complete (or each missing row is `Not opened` with search), investigate independent Pass 2 families **in parallel** when the session can dispatch subagents. Each family must still meet the §21.5 predicate on its own opened path. If parallel dispatch is unavailable, continue sequentially. Do not start Pass 2 work that shares an unopened write path still owed to Pass 1.

### 21.7 Resume and Investigation Context

Before continuing in a new session:

1. Read `operation-backlog.md` and the in-progress operation’s trace.  
2. Load referenced claim/evidence IDs from `docs/deep-analysis/state/` when present.  
3. Run `project_state.py check-freshness` when state exists; do not auto-reject claims.  
4. Confirm cited paths still exist; mark drift in backlog.  
5. Continue from **Next action** — do not invent prior chat memory.

### 21.8 I1/I2 integrity (optional helpers; unchanged contracts)

- I1/I2 are **helpers**, not the understanding goal. An understanding run may finish without initializing state.  
- When used: investigation discovers; I1 captures claims/evidence/deps; I2 freshness and independent verification.  
- Freshness never auto-rejects. Only `record-verification` sets verified/partial/rejected/conflicted.  
- Append-only verification history. Verifier isolation rules in §20 unchanged.  
- No parallel claim store inside the Operation Backlog.  
- Further kit engines beyond this are frozen (`understanding-first-freeze.md`).

### 21.9 Architect Documentation Pack (`Documentation/`)

Primary **human-readable** deliverable for `operation_first` (and recommended when the user asks to understand a project). Write under the **target repository root**. Design: `docs/architecture/2026-12-08-module-pack-documentation-design.md`. Structural templates: [state-templates/module-pack/](state-templates/module-pack/).

```text
Documentation/
  PROJECT_OVERVIEW.md
  REPOSITORY_MAP.md
  BACKEND_ARCHITECTURE.md
  FRONTEND_ARCHITECTURE.md
  DATABASE_ARCHITECTURE.md
  BUSINESS_MODULES.md          # index into Modules/ — not the knowledge base
  CROSS_MODULE_FLOWS.md        # cross-module flows only
  TECHNICAL_RISKS.md
  DEVELOPMENT_GUIDELINES.md
  Modules/
    README.md
    <ModuleName>/
      README.md
      DOMAIN.md
      API_AND_UI.md
      WORKFLOWS.md
      INTEGRATION.md
```

#### Module Pack (required shape)

When a major business module has investigated (or externally blocked) critical/high operations, write **all five** files under `Documentation/Modules/<ModuleName>/`. Do not ship a pointer-only `README.md` that defers understanding to `docs/deep-analysis/execution-traces.md`.

| File | Owns | Must not own |
| --- | --- | --- |
| `README.md` | Coverage; responsibility from opened handlers; registration/facades/jobs; path; short pointers to WORKFLOWS sections | Full workflow steps; full API tables |
| `DOMAIN.md` | Entities/tables seen in opened code; business rules; quantity signs; branch flags; states; named validation errors | Full create/delete sequences; inventing unopened tables |
| `API_AND_UI.md` | HTTP/route/action/permission/Vue; “behavior → WORKFLOWS §…”; explicit not-opened routes | Stock/posting step narratives |
| `WORKFLOWS.md` | Document-type cards; Effect contracts; numbered Body-traced steps; errors/rollback; short sequence diagram when useful | Replacing steps with “see OP-*”; inventing missing steps; investigated without card |
| `INTEGRATION.md` | Facades; outbound/inbound; jobs; procedures; **If you change X** blast radius | Full UI catalogs; full internal create narratives |

**Self-containment test:** a new developer who opens only that module folder can answer responsibility, main rules, main screens/APIs, main workflows and side effects, and critical relationships — without reading `docs/deep-analysis/` first. Optional footer link to a trace id is allowed; it is never a substitute for prose.

**Coverage-depth test (not file-count):** for every critical/high operation family of that module that reached `investigated`, `WORKFLOWS.md` has a three-tier Coverage block (§21.5 item 28), numbered Body-traced steps with path/symbol/line citations, named error codes from opened validators, side effects with in-request vs job honesty, and post-save try/catch outcomes when present. Call-site-only callees are never given write narratives. Families still `not_started` / `partially_investigated` appear in Coverage as `Not opened` — never summarized as if the standard path applies to them.

**Empty headings fail.** Every required section holds code-backed content or an explicit `Not opened in this pass` / `[UNKNOWN]` / `[NEEDS INVESTIGATION]`.

**Partial packs are preferred to fake completeness.** If only some families were investigated, write the five files with honest Coverage and fill WORKFLOWS for those operations only — then **return to the Operation Investigation Loop** for remaining critical/high families before calling the module or run done. Modules with no selected operations: omit the folder, or a README that states out-of-scope — never five empty shells.

#### Projection from investigation (not a new pipeline)

- `operation-backlog.md` and `execution-traces.md` remain the investigation/resume store under `docs/deep-analysis/`.
- Use **compact traces** during the Operation Investigation Loop (§21.10). Expand into Module Pack prose only at **single projection** after critical/high backlog items are `investigated` or externally `blocked`.
- I1/I2 remain optional helpers. They do not replace Module Pack prose. Claim IDs are not required for `investigated`.
- If a trace contains a fact the module omits, that is a projection failure.

#### Projection gate (block final Module Pack prose)

Do **not** write final `Documentation/Modules/**` side-effect sentences until this gate passes (interim compact traces under `docs/deep-analysis/` are the mid-run store — do not merge Module Packs early):

1. Pass 1 depth spine items that exist in evidence are `investigated` or externally `blocked` (§21.6).  
2. Every inventory/dealer/GL claim names whether the opened path **schedules a job**, **writes in-request**, or is **`Not opened`** — never “updates balance” from a schedule-only call site.  
3. Every posting claim cites the opened `AutomaticPosting` (or equivalent) override or states Not opened.  
4. Multi-save workflows list each `SaveChanges`/post boundary and the partial-failure residue.  
5. Delete claims cite the subtype override (e.g. empty `UpdateItemBalance`) when one exists.  
6. Orphan reverse-balance SQL searched for that area; unused-from-API procs named or search recorded.  
7. Idempotency described only from this tree’s middleware predicate (exact protected routes and key rules — never import another checkout’s path list).  
8. Organization / AI / Mobile packs that exist in evidence are not login-or-capabilities-only: either stream/admin ops are documented from opened handlers or Coverage lists them `Not opened`.  
9. Investigated paths in `API_AND_UI.md` include screen + permission + controller when a UI exists.  
10. Sales (or equivalent) create workflows state opened validation gates (discount/credit/stock/cost freeze) or `Not opened` — not “validates then saves” alone.  
11. Module `README` + `WORKFLOWS` include Body-traced / Call-site only / Not opened with symbols; Body-traced entries cite line ranges.  
12. No write narrative for a Call-site-only symbol (job/`Execute`/facade body) until that body is Body-traced or listed Not opened.  
13. Numbered steps stop where reading stopped; unread tails are explicit.  
14. Stock/dealer-moving create **and** delete satisfy the §21.5 item 35 effect contract (four-way answers for ItemStores, dealer, GL, and delete-specific outcomes) — reliability of these sentences is the Module Pack trust bar.  
15. Each such family has a Document-type card (§21.5 item 36) above the long steps.  
16. `Documentation/Modules/README.md` document-type index is present and does not generalize across types (§21.5 item 38).  
17. Stock/posting modules include DOMAIN flags + named errors tables and INTEGRATION “If you change X” when shared facades/jobs were Body-traced.  
18. §21.12 checklists that apply to evidence (sales, purchase/inventory-beyond-stocktaking, finance edits, org auth, Mobile, AI, root, **daily developer map**) are Body-traced or `Not opened` — Pass 2 sales-sibling prose is forbidden until those Pass 1 rows clear.  
19. Opened balance validators document **all** opened branches in order (not a single collapsed outcome).  
20. Proof report contains the §21.12 Fact checklist **and** Topic coverage (covered/partial/missing) tables.  
21. Inventory add/issue/scrap/transfer and purchase return/PO are not left unopened while Pass 2 POS/restaurant/sales-return packs are written.  
22. **Daily map bar:** investigated modules’ `API_AND_UI.md` link Vue file+route for write ops; root FRONTEND/DATABASE cover stack keys, build modes, and SQL catalog names beyond create-path scripts — document-ops-only packs with thin org/frontend fail even at 49/49 workflow sections.

Failing the gate means return to the Operation Investigation Loop — not a thinner Module Pack that over-claims.

#### Honesty when projecting (avoid over-generalization)

- Document **per document-type / override** behavior. Never generalize a base handler’s virtual method (for example `UpdateItemBalance`) to every subtype without opening that override.
- Distinguish **in-request** side effects from **scheduled jobs** per caller (do not assume every module posts like every other). Scheduling a job is not the same as writing `ItemStores`/`Dealers` in-process.
- Posted-delete rules, stock restore on delete, and automatic posting must be stated from the opened path — not from a sibling document type.
- Never invent rules to close gaps that prior documentation mentioned but code did not confirm; leave `[UNKNOWN]` / `Not opened`.
- Prior documentation from another machine/path may describe different middleware helpers or balance write order. Re-open **this** repository’s files; mark foreign-tree claims `[NEEDS INVESTIGATION]` until matched here.
- Prefer the benchmark Module Pack style: Coverage tiers first, then numbered Body-traced steps, then a short sequence diagram when it clarifies job vs in-request boundaries. Volume without citations fails.

#### Anti-duplication

- One operation’s steps live in `WORKFLOWS.md`. Other files may point in one line; they must not re-list every step.
- Root `BUSINESS_MODULES.md` indexes module folders; it is not a substitute for the five files.

#### Merge and manual preservation

- Same honesty labels: `[VERIFIED]` / `[INFERRED]` / `[UNKNOWN]` / `[NEEDS INVESTIGATION]` (or Verified / Inferred / Unknown / Needs investigation). Use labels on sensitive claims; do not turn Module Pack files into auditor scorecards.
- Cite real paths, types, and methods. Do not invent rules. Do not copy secrets.
- `CROSS_MODULE_FLOWS.md` records important end-to-end flows that were traced (sequence diagrams allowed when helpful).
- Keep machine/resume artifacts in `docs/deep-analysis/`. Do not replace `Documentation/` with registry-only output.
- Also write `docs/deep-analysis/project-understanding-report.md` and paste a chat summary. Note a one-line Module Pack self-containment result per written module.
- If `Documentation/` (or a module file) already has `<!-- deep-analysis:manual -->`, or the user forbids overwrite, write beside it as `Documentation.generated/` and say so in the chat summary.
- Otherwise **merge**: read the existing file; keep still-correct facts; update sections the new investigation changed or completed; on contradiction, correct with citation or mark `[NEEDS INVESTIGATION]` — never silently drop the conflict.
- Do not overwrite `docs/project-context/` files marked `<!-- project-intelligence:manual -->`.

#### Practical success gate (example: Sales)

When `Documentation/Modules/Sales/` is in scope, a reader using **only** that folder must be able to answer: responsibility/registration; domain rules affecting invoice create (**including** discount/credit/stock/line-cost rules from opened validators); create/delete/edit routes and screens with permission names; **standard create and delete** workflows including stock/dealer/GL/jobs and failure behavior (delete stock from the **sales delete override**; balance writes only where the opened path writes or schedules); whether safe/validator results are enforced or discarded; each other major sales-family type found in evidence (POS, restaurant, returns, concrete, …) either documented from opened overrides or listed Not opened; integration callers/callees; idempotency from **this** tree’s middleware only; and what remains unopened. Adapt the same gate to Organization (admin ops + bootstrap links), AI (stream path), Financial (masters + non-voucher ops), and Mobile (each API family).

### 21.10 Speed of execution (write budget)

Same Pass 1/2 depth and §21.5 predicates. Reduce wall-clock by cutting mid-run ceremony — not by skipping families or softening the projection gate. Design: `docs/architecture/2026-12-08-faster-understanding-execution-design.md`.

**Investigation write budget (Operation Investigation Loop):**

1. Maintain `operation-backlog.md` (statuses + Next action) and append **compact** `execution-traces.md` entries only.  
2. Do **not** write/merge `Documentation/`, Module Packs, root Architect files, or a done `project-understanding-report.md` mid-run.  
3. Chat: at most a one-line progress note when continuing — no backlog table dumps or status-only turns.  
4. **Evidence recording (required for incremental reuse):** `project_state.py init` on first understanding run; `add-evidence` for opened path:symbol; reuse `find-evidence` when validity=`valid`. Claim IDs are not required for the §21.5 `investigated` predicate — they enable later invalidation.  
5. **`inventory.py`:** run at discovery/resume and when a new path must enter scope. Do not re-run after every operation batch in `operation_first`. Inventory also refreshes `intelligence_index.py`.

**Compact trace contract** (per operation, enough for resume + projection):

- Entry points (UI/API/job as present).  
- Ordered `file:symbol` hops for the opened path.  
- Sync vs scheduled job boundary.  
- Side effects (stock/dealer/GL/jobs) with schedule-vs-write honesty.  
- Validator/middleware Result checked vs discarded when on the path.  
- Create and delete/void notes when both exist; subtype overrides named.  
- Multi-`SaveChanges`/post boundaries when present.  
- Unknowns / Not opened with search terms.  
- No essay prose until single projection expands into Module Pack `WORKFLOWS.md`.

**Single projection:** after all critical/high backlog items are `investigated` or externally `blocked`, run the §21.9 projection gate **once**, then write/merge all Module Packs + root `Documentation/` + `project-understanding-report.md` in one pass (merge rules unchanged).

**Pass 2 parallelism:** as in §21.6 — parallel independent families after Pass 1 when subagents are available; each family still meets §21.5 alone; use `project_state.py doc-lock --module <Name>` so Module Pack writers do not clash.

### 21.11 Incremental code intelligence (extend I1/I2)

Design: `docs/architecture/2026-12-08-incremental-code-intelligence-design.md`. Tools: `intelligence_index.py`, extended `project_state.py`. **No second evidence store.**

**First run:** inventory + `intelligence_index.py update` → full Pass 1/2 depth (§21.5) → record evidence/claim_deps while tracing → single Module Pack projection → `record-metrics` with measured counters only.

**Subsequent run:** `intelligence_index.py update` (skip unchanged fingerprints) → `check-freshness` (direct + transitive call/SQL deps) → backlog = invalidated / `needs_revalidation` only → reuse `valid` evidence via `find-evidence` → update impacted Module Packs → metrics vs prior `run_metrics.json` entry. Never invent time savings without measured fields.

**Full audit:** `check-freshness --full-audit` (or user asks for full audit) marks all claims stale / evidence `needs_revalidation` and forces re-open — cache cannot keep `verified`.

**Indexes under `docs/deep-analysis/state/`:** `repo_index.json`, `symbol_index.json`, `call_graph.json` (confirmed vs candidate edges), `sql_index.json` (orphan **candidates** with reflection/dynamic-SQL caveats — never hard “orphaned” from missing direct C# alone), `run_metrics.json`.

**Stale evidence** must never be presented as verified or returned by `find-evidence`.

**Impacted Module Pack refresh:** after invalidation, update only Module Packs whose operations were reinvestigated (Document-type cards + Effect contracts + index rows). Do not rewrite unrelated modules. Merge rules in §21.9 still apply.

### 21.12 Fact-completeness bar (spine over sibling volume)

**Metric that matters:** required **topics** Body-traced (or explicitly `Not opened` with search) — **not** Module Pack file count, **not** word count from Pass 2 sales siblings. A run at ~50% words with many sales extras while inventory add/issue/scrap/transfer and finance **edits** stay missing is still a **failed** understanding run.

**Single seed source — do not discover Pass 1 topics only from later gap reports.** For ERP-like Plugin trees, seed `operation-backlog.md` from **[state-templates/benchmark-topic-catalog.md](state-templates/benchmark-topic-catalog.md)** × repository evidence in **one** selection pass (all catalog rows that match handlers/routes/config/projects). The numbered checklists below are the same catalog, inlined for agents that only open `reference.md`. Prefer **this tree’s** opened code over any prior documentation when they disagree. Never copy foreign-tree path names (`IsPurchaseCreatePath`, …) that are absent here.

#### Standard sales create+delete checklist (block Pass 2)

When standard sales create/delete exist in evidence, do **not** start POS/restaurant/sales-returns/concrete until each row is Body-traced or `Not opened`:

1. Discount **equation** + user max-discount gate + named errors.  
2. Credit-sale permission gate; **NoOpenSafeFound** (or equivalent) when present.  
3. **Full** `ValidateBalance` (or equivalent) branch order — earlier branches before empty-`if` / components paths; never collapse to one outcome; caller checks vs discards (cite line).  
4. `GetItem` (or equivalent) bugs when opened.  
5. Line cost freeze: name the cost procedure/helper opened (e.g. last-cost-by-date) + how the edit screen reads that cost.  
6. History-line / immediate-update flag gating.  
7. Effect contract: open `UpdateItemBalance` (or equivalent) **body** — state in-request `ItemStores` write vs schedule-only vs both, from **this** tree only; dealer / GL for create **and** delete.  
8. After-save: QR job schedule, ZATCA flags, source consumed-quantity update, agent/visit hooks.  
9. Delete: posted guard; delete stock override; dealer job on delete.  
10. Document-type card at top of Sales WORKFLOWS.

#### Purchase + inventory-beyond-stocktaking (block Pass 2)

When handlers exist in evidence, each is its own Pass 1 backlog item with create (and edit/delete when present) Body-traced or `Not opened` — **do not** leave these unopened while writing Pass 2 sales siblings:

1. Purchase create/**edit**/delete: positive sign + flag + in-request update + posting (result checked/discarded); expenses; serials; `ValidateReferenceNumber` (or equivalent); tax; secure source; cost helpers (`UpdateItemCostPrice` / PerfectlyMade variant when present); edit blocked when an add-order (or equivalent) exists.  
2. Purchase **return**.  
3. Purchase **order** (+ payment-on-PO when present).  
4. Inventory **add** order / **issue** order.  
5. **Scrap** settlement.  
6. Warehouse **transfer**.  
7. Stocktaking close: balance equation when opened (e.g. opening + SUM); each save/post boundary.  
8. Shared inventory create/edit base path: document as its own steps when overrides call into it — do not only describe one subtype.

#### Finance checklist (create is not enough)

When present in evidence:

1. Bank/safe/payment-method / income/expense/transfer / journal create+delete (already common).  
2. **Edit** paths: collection, payment, allowance, income, expense, transfer — including attachment notes that do **not** revert when opened.  
3. Income/expense **line items** + automatic account creation when present.  
4. `HandleSourceTransactionId` (or equivalent) **body** (e.g. clears posted voucher id without deleting the line).  
5. Posting/unpost: whether the procedure inserts the voucher; periodic stocktaking clearing of add/issue/transfer/scrap flags when present.  
6. Dealer balance: assign vs sum when both patterns appear.  
7. Cost centers + account groups; customer/supplier allowance movements; transfers/settlements.

#### Organization / auth checklist

When present:

1. **Login** / `Users` auth path (not only password-change).  
2. Password-change **steps**.  
3. Support **tickets**.  
4. **Locked period** enforcement.  
5. Fiscal-year **validation** (rules, not lookup-only).  
6. Licensing / GL-status flag endpoints when present.  
7. Company/branch/user create+edit: logo, scrap accounts, agent, extra tax, `ValidateManualVouchers` (or equivalent) when present; favorites; delete user/branch.

#### Mobile + AI checklist

When present:

1. Mobile: full **transaction-type table** on create; **edit** (including named “editing sales not available” errors); **delete** (including return-purchase routing to delete PO when opened); **bulk** invoices; `SetDisplayCustomerBalance` (or equivalent).  
2. AI: stream path + **SSE shape** when present; sales-summary tool **body** (and DB proc name when opened); **chat monitor**; provider **retry / fallback models**; busy limit + timeout; `SendStream` (or equivalent).

#### Root / cross-cutting checklist (block “architecture done”)

1. ConnectionStrings **key names** (never values).  
2. Second product/host DB switch when present.  
3. Solution/repo map deltas (projects outside solution, duplicate refs, Framework reporting, missing tests).  
4. Facade `Register*` order; modules with **no** Register*.  
5. Frontend stack (state, HTTP, router mode, UI kit, validation, i18n).  
6. Database projects map + procedure inventory.  
7. Posting: duplicate helpers; dynamic SQL.

#### Proof report

`project-understanding-report.md` must include:

1. **Fact checklist** — each §21.12 / catalog row → Body-traced citation or `Not opened`.  
2. **Topic coverage** — covered / partial / missing for catalog rows present in evidence, split by **Done bar** layers A (document ops), B (daily map: screens/read routes/SQL catalog/tool names), C (root stack).  

Pass 2 sales siblings completed while Pass 1 catalog rows (including B/C) are empty ⇒ run **not** done. Full WORKFLOWS section counts without screen↔route / SQL catalog / frontend stack tables still fail. File/word count is not the metric.

