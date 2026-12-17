# Using the kit

Install first. Skills and agents are not active until they are in Cursor's directories or in the repository you opened. See the README.

## After install — one prompt for understanding (use only this)

Paste this once on the application repository (`kit-guide-ar.html` §4). Other prompts below are for bugs/features after understanding.

```text
/deep-project-intelligence

Understand this repository as completely as source evidence allows (operation_first).
Do not invent business rules. Do not modify application source or original docs.

Hard stop + auto-continue: Do NOT finish, do NOT ask me to resume, and do NOT end a turn with only a status summary while any critical/high operation in docs/deep-analysis/operation-backlog.md is still not_started, in_progress, or partially_investigated — unless blocked by a real external limit (live database only, missing source/binary). After each batch, immediately continue the next item in the same investigation. Cover every major operation family found in evidence (including separate POS/restaurant/concrete handlers, purchase, returns, stocktaking, posting/unpost, balances, delete/void, manufacturing, integrations, offline paths, Organization admin, AI chat stream, Mobile non-invoice APIs, finance masters when present) — not a small sample. Open each document-type override (do not generalize from the shared base). Record whether validators/middleware results are checked or discarded. Trace create and delete when both exist. Depth before breadth: seed Pass 1 from benchmark-topic-catalog.md × evidence in one selection pass (do not wait for successive gap reports); finish every applicable §21.12 Pass 1 checklist before any Pass 2 sales-sibling prose (sales create+delete depth including UpdateItemBalance body / discount equation / cost helper name / NoOpenSafeFound; purchase create/edit/delete + purchase return/PO; inventory add/issue/scrap/transfer each as its own family; stocktaking equations; finance edits + income/expense lines/auto-account + HandleSourceTransactionId; org login + locked period + fiscal-year validation + tickets + licensing; Mobile type table + edit/delete/bulk; AI SSE + tool bodies + monitor + retry/fallback; root connection keys + Register* + frontend stack + DB/proc map) — do NOT Body-trace or project POS/restaurant/sales-returns/concrete while those Pass 1 rows are incomplete; extra sales-sibling words while inventory/finance-edit/auth topics are missing = failed run.  Daily developer map required even when WORKFLOWS ops are complete: Vue file+route for investigated write paths, read/settings/lookup route inventory, SQL catalog names beyond create-path scripts, frontend stack/build/VUE_APP_* keys, AI registered tool name list. Proof report must include §21.12 Fact checklist and Topic coverage (covered/partial/missing) tables. Login-or-capabilities-only packs fail when admin/stream/other families exist in evidence. Module Coverage must use Body-traced vs Call-site only vs Not opened with path/symbol/line ranges; never narrate writes for Call-site-only callees; numbered steps stop where reading stopped; name concrete error codes. Stock/dealer types need a Document-type card + Effect contract for create and delete before investigated; Modules/README must index each document family separately. Speed: same depth, less ceremony — mid-run keep only compact execution-traces, backlog status/Next action, and I1 evidence for opened symbols; do not write/merge Documentation/ or a done project-understanding-report mid-run; inventory.py only at discovery/resume/new scope (refreshes intelligence_index); after Pass 1, parallelize independent Pass 2 families when subagents are available (doc-lock per module); single Documentation projection when the backlog closes and the projection gate passes; subsequent runs reuse valid evidence after check-freshness (full-audit forces re-verify) (no “updates balance” without opened write path). Module packs must be self-contained and coverage-deep, not five empty files. Only if the platform hard-stops the session: checkpoint Next action and stop. Never claim 100% when true blockers remain.

1) Map the repository (solutions, frontend, backend, database, jobs, auth, integrations, existing docs).
2) Select all major business operations from evidence, write docs/deep-analysis/operation-backlog.md, list them once, proceed immediately.
3) For each selected operation, trace: screen → API → auth → services → DB/SPs → jobs → inventory/accounting side effects → errors/rollback → cross-module links. Write docs/deep-analysis/execution-traces.md. Label VERIFIED / INFERRED / UNKNOWN / NEEDS INVESTIGATION.
4) Reconcile existing documentation when present. Consolidate architecture, risks, and shared services.
5) Only when critical/high backlog items are investigated or externally blocked, write the Architect Documentation Pack at Documentation/ (same shape as a Principal-Architect pack):
   PROJECT_OVERVIEW.md, REPOSITORY_MAP.md, BACKEND_ARCHITECTURE.md, FRONTEND_ARCHITECTURE.md, DATABASE_ARCHITECTURE.md, BUSINESS_MODULES.md, CROSS_MODULE_FLOWS.md, TECHNICAL_RISKS.md, DEVELOPMENT_GUIDELINES.md, and Documentation/Modules/<Module>/{README,DOMAIN,API_AND_UI,WORKFLOWS,INTEGRATION}.md for each major module (self-contained; not pointer-only to deep-analysis).
   Keep resume artifacts in docs/deep-analysis/. Also write docs/deep-analysis/project-understanding-report.md and paste a clear summary in this chat. Useful extras only when helpful: domain-glossary.md, history-evidence.md, getting-started.md, change-playbooks.md, comprehension-test.md.
```

## Learn a repository quickly (optional index)

```text
Run Project Intelligence on this repository.
```

This writes `docs/project-context/` and does not change application source. Prefer the one-prompt deep path above when you need end-to-end operational detail. Details are in [usage.md](usage.md).

Type `/` in Agent chat and search for the skill name. A skill with no `disable-model-invocation` flag can also be selected by the agent when the request matches its description. `engineering-report` runs only when you invoke it.

To keep one skill in context for a whole chat, invoke it and pin it as a mode with Option+Enter on a Mac.

Subagents are separate from skills. Ask for one by name, or mention it with `/principal-tech-lead` when Cursor shows it. The parent agent may also delegate from the agent's description. The lead, security reviewer, and independent reviewer do not edit files.

## Documentation-campaign mode (`full`) without Operation-First

```text
/deep-project-intelligence

Mode: full.
Team-grade deliverables (glossary, history evidence, getting-started, lifecycles, catalogs, change playbooks, comprehension test) are required. Deep runs use Phases 0–11 with project profile, middleware/runtime gates, evidence schema, multi-dimension coverage, framework adapters, and an independent auditor. After either command, write the proof report (`project-intelligence-report.md` or `project-understanding-report.md`) and paste a chat summary of what was understood, docs written, coverage, evidence, and gaps. See each skill's `reference.md`. Never claim 100% understanding or that the project is fully understood just because the scan finished; report the measured score.
Inventory this repository with inventory.py and reconcile all existing documentation sources against the code.
List doc sources (if any): SourceA=<path>, SourceB=<path>.
Work in batches, save file and symbol registries after every batch, keep conflicts visible, and produce docs/deep-analysis/ and docs/unified/.
```

## Before changing stock, balance, or delete (daily)

Open the Module Pack first — do not guess from a sibling document type.

```text
Before I change sales invoice delete / item balance / dealer balance:
1) Open Documentation/Modules/README.md and find that document family's row.
2) Open its Document-type card and Effect contract in WORKFLOWS.md (create AND delete).
3) Summarize ItemStores, dealer, and GL as in-request / job / no-op / Not opened with citations.
4) Only then propose the smallest code change. Do not invent effects for Not opened cells.
```

## Map a feature before touching it

```text
/codebase-intelligence
Trace sales invoice posting from the Vue screen to the stored procedure.
Tell me who calculates the total, where TenantId is applied, and which files a discount bug would touch.
Do not propose a redesign.
```

## Plan a bug fix, then implement it

```text
/senior-engineer-workflow
Header discount is applied after tax on sales invoices. The posted total in SQL does not match the screen.
Find the implemented order, name the files, and make the smallest fix that keeps line discounts and the API payload unchanged.
Run the existing invoice test and report the command output.
```

For a change that crosses the screen, the API, and a procedure:

```text
/principal-tech-lead
Plan a fix for header discount being applied after tax.
Do not edit files. Tell me which of the backend, frontend, and database agents should execute, and what must stay compatible.
```

After you accept the plan:

```text
/backend-engineer
Implement the approved plan only. Do not add packages or change the DTO.
```

```text
/database-engineer
Update the posting procedure from the approved plan. Keep the existing parameters and tenant predicate.
```

## Audit a calculation without changing it

```text
/business-logic-auditor
Review how sales invoices apply line discount, header discount, and tax.
Compare the Vue screen, the API, and the posting procedure.
Do not change code. I need the formula as implemented and the edge cases that disagree.
```

## Review a diff you are about to call done

```text
/git-diff-guardian
Review the current diff. List unrelated hunks, lockfiles, and contract or migration mismatches.
```

```text
/independent-code-reviewer
Review the current diff against the discount fix. Severity only. Do not rewrite it.
```

```text
/security-reviewer
Check the invoice changes for cross-tenant reads, a client-supplied TenantId, and SQL built by string concatenation.
```

```text
/engineering-report
```

## Debug a failure

```text
/production-debugging
Posting invoice 18422 returns SqlException "too many arguments specified" from dbo.PostSalesInvoice.
Find the caller and the procedure. Propose the smallest fix. Do not raise the command timeout.
```

```text
/offline-first-engineering
Offline invoice create succeeds, then sync creates a second posted invoice.
Trace the Dexie row and the replay request. Do not change online save behavior.
```

## Change one stack

```text
/vue-erp-frontend
Add the existing customer lookup to the sales invoice header.
Use the shared component and the current Vuex module. Do not convert the component to the Composition API.
```

```text
/sql-server-expert
Review dbo.PostSalesInvoice before I change the discount order.
List parameters, result sets, the transaction behavior, and any statement that can write another tenant's rows.
```

```text
/multi-tenant-security
The new invoice GET loads by id through Dapper.
Confirm it cannot return another tenant or another branch. Do not add a tenant column if this query is already scoped.
```

```text
/api-contract-validator
I need to add an optional headerDiscountBasis field to the invoice response.
Compare the DTO, Mapster register, serializer, and the Vue caller. Tell me if this breaks current clients.
```

```text
/dotnet-backend-expert
Handle the new optional field in the existing invoice query handler.
Reuse the current MediatR and Mapster registration. Do not add a repository layer.
```

```text
/database-migration-reviewer
Review the new SQL script that adds HeaderDiscountBasis.
Tell me the deploy order and whether it locks or rewrites existing rows.
```

```text
/frontend-performance
The invoice line grid loads every line into b-table.
Check whether the API already pages. Do not add a virtual-scroll library.
```

```text
/flutter-clean-architecture
Add the invoice total to the existing invoice detail screen.
Follow the state library this feature already uses. Do not add a package or a new layer folder.
```

```text
/nestjs-backend-architect
Add the optional discount basis to the existing Nest invoice endpoint and Prisma query.
Do not add a module or a second ORM.
```

```text
/react-nextjs-engineering
Add the discount basis field to the existing invoice form.
Use the React Hook Form and MUI pattern already on that form. Do not add a form library.
```

## Verify

```text
/automated-testing
Run the narrowest existing test for the invoice discount change.
Report the command, exit code, and summary line. If there is no test, say NOT RUN and build only the project you changed.
```

```text
/qa-engineer
Verify the discount change. Do not edit production code. If a test fails, quote the assertion and stop.
```

## Refactor only when you asked

```text
/safe-refactoring
Extract the tax-inclusive total in SalesInvoiceCalculator into a private method.
Do not change the result, the public method, or any other file. Show me the git diff.
```
