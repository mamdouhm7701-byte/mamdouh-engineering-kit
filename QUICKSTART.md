# Quickstart

Use this when Git, Python 3, and Cursor are already installed. The full explanation of every step is in [INSTALLATION.md](INSTALLATION.md).

Plan on about five minutes after the repository download and GitHub login are finished.

## 1. Clone

```bash
git clone https://github.com/mamdouhm7701-byte/mamdouh-engineering-kit.git
cd mamdouh-engineering-kit
```

## 2. Install

macOS or Linux:

```bash
chmod +x installer/install.sh
./installer/install.sh
```

Windows PowerShell, from the same folder:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\installer\install.ps1
```

The last line must start with `Verified mamdouh-engineering-kit` and include the version from the `VERSION` file. Current source version: `1.2.1`.

## 3. Reload Cursor

Open the Command Palette and run **Developer: Reload Window**.

## 4. Understand the project (this one prompt only)

Open the application folder → Agent chat → paste **only** this (same as Arabic guide §4). Other prompts in the guide are for bugs/features **after** understanding — not instead of this.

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

## 5. Read the result

In that application repository, open:

- `Documentation/` (architect pack — same shape as a Principal-Architect dump)
- `docs/deep-analysis/operation-backlog.md`
- `docs/deep-analysis/execution-traces.md`

If you ran Project Intelligence only, open `docs/project-context/discovery-report.md` and the other `docs/project-context/` files instead.

Sections marked `[UNKNOWN]` / `[NEEDS INVESTIGATION]` still need evidence from opened source paths. Never treat a finished scan as 100% understanding.

Next: [INSTALLATION.md](INSTALLATION.md) step 7 for resume, feature, debug, review, performance, and refactor prompts. If a command failed, use [TROUBLESHOOTING.md](TROUBLESHOOTING.md).
