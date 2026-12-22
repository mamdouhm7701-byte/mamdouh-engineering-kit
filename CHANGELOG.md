# Changelog

## 1.2.1

- Shorten the Codex instructions and route routine tasks to the closest engineering skill.
- Limit project discovery and memory updates to relevant evidence and changed facts.
- Clarify when to retry failed checks, how to classify failures, and how to report skipped or empty test runs.

## 1.2.0

- Personal kit id `mamdouh-engineering-kit`, adapted from the MIT-licensed original.
- One always-on rule, `core-session.mdc`. Previous always-on rules stay available as task-selected rules.
- Added `project-memory` and `qa-intelligence`.
- Added dry-run, backup, rollback, health, capability switches, project init, and a Codex install path that does not edit `config.toml`.
- Windows install no longer installs Python. `git pull` no longer reinstalls the kit.

## Unreleased

- Freeze Pass 1 `benchmark-topic-catalog.md` as complete: Done bar layers A (document ops) + B (daily map) + C (root stack), this-tree idempotency, proof-report Topic coverage split by layer; no further catalog growth from successive gap reports (`understanding-first-freeze.md`).
- Raise the daily developer map bar after document-ops parity: require Vue screen↔route tables, read/settings/lookup route inventory, SQL procedure/view/index catalog beyond create-path scripts, frontend stack/build/`VUE_APP_*`/config group names, Framework project names + TFMs, and AI registered tool **name** lists (§21.12 catalog items + API_AND_UI template + projection gate item 22).
- Ship a **complete** Pass 1 `benchmark-topic-catalog.md` (root + sales + purchase + inventory + accounts + financial + org + mobile + AI) so agents seed the backlog once from catalog × evidence instead of learning topics from successive gap reports; wire §21.12 / hard-stop / SKILL to that catalog.
- Raise §21.12 after ERP topic-coverage gap (~41%): move inventory-beyond-stocktaking (add/issue/scrap/transfer, purchase return/PO), finance **edits**, org login/locked-period/fiscal validation/tickets, Mobile edit/delete/bulk, and AI SSE/tool-bodies/monitor/retry into Pass 1; deepen sales/purchase partials; require Topic coverage (covered/partial/missing) in the proof report; forbid Pass 2 sales siblings while those Pass 1 topics stay unopened.
- Lock fact-completeness over sibling volume (§21.12): mandatory standard-sales create+delete checklist (full ValidateBalance branch order, discount/credit, GetItem bugs, line-cost, Effect contract, QR/source-consumed), root/cross-cutting facts (connection key names, Register* order, frontend stack, DB/proc map, dual posting queries), finance/org/AI extras; forbid Pass 2 POS/restaurant/returns prose until the sales checklist clears; proof report Fact checklist table; hard-stop + projection gate updated.
- Daily-trust Module Pack upgrades (ordered): Document-type cards; `investigated` requires card+Effect contract for create/delete; Modules README per-type index; INTEGRATION “If you change X”; DOMAIN flags + named errors; impacted-pack-only refresh on incremental runs; GUIDE daily prompt before stock/balance/delete changes (§21.5 items 36–40).
- Make stock/dealer/GL create+delete effect reliability the Module Pack trust bar (§21.5 item 35 + effect-contract table in WORKFLOWS template): in-request vs job vs no-op vs Not opened, with delete overrides cited separately from create.
- Require Module Pack methodology depth: Body-traced vs Call-site only vs Not opened with line ranges, numbered steps that stop where reading stopped, named error codes, and post-save try/catch outcomes (§21.5 items 28–34).
- Raise Pass 1 / §21.5 for complementary operational coverage: Organization admin ops, host bootstrap, AI chat stream body, sales create validation depth, finance masters and non-voucher finance ops, Mobile families beyond one invoice type, and screen+permission+controller maps — while keeping stock/GL depth and this-tree idempotency/facade honesty.
- Incremental Code Intelligence Engine (extend I1/I2): `intelligence_index.py` repo/symbol/call/SQL indexes with fingerprint reuse; transitive `check-freshness` + `--full-audit`; `find-evidence` / `doc-lock` / `record-metrics`; first run keeps full §21.5/§21.9 depth; subsequent runs reinvestigate only invalidated work (`reference.md` §21.11).
- Speed up understanding runs without cutting depth: investigation write budget (compact traces + backlog only mid-run), inventory only at discovery/resume/new scope, Pass 2 parallelism after Pass 1, and a single Documentation projection after the backlog closes (`reference.md` §21.10).
- Enforce depth-before-breadth (Pass 1 spine before sibling families) and a Module Pack projection gate so side-effect claims cannot ship without opened facade/job/posting bodies.
- Tighten Operation-First from real ERP doc diffs: facade-vs-job honesty, multi-SaveChanges partial commits, open AutomaticPosting overrides, orphan SQL with no C# caller, validator shadowing bugs, edit after create/delete, Mobile/AI as module packs, and idempotency predicates only from this tree.
- Raise Operation-First completion bar: open document-type overrides (not base alone), record Result checked vs discarded, cover create and delete, idempotency lifecycle, and every major family in a module before calling understanding done; Module Pack must pass coverage-depth not just five filenames.
- Require a five-file Module Pack under `Documentation/Modules/<Module>/` (`README`, `DOMAIN`, `API_AND_UI`, `WORKFLOWS`, `INTEGRATION`) so each module is a self-contained daily reference; ship templates under `state-templates/module-pack/`; refresh README Features and rebuild `docs/kit-guide-ar.pdf` from the Arabic HTML guide.
- Auto-continue understanding runs: after each batch immediately start the next critical/high item; do not ask the user to resume or stop on status-only summaries.
- Make `Documentation/` the primary human-readable deliverable for understanding runs (Principal-Architect pack shape: Overview, maps, architectures, modules); keep resume state in `docs/deep-analysis/`.
- Strengthen understanding prompt/skill: do not stop early; cover all major operation families; finish only when critical/high backlog items are investigated or externally blocked.
- Simplify Arabic guide: one understanding prompt only (§4); other prompts marked as post-understanding (bug/feature) or advanced appendix; rebuild PDF.
- Freeze further kit feature expansion; success = autonomous deep understanding like the original Principal-Architect prompt (`docs/architecture/understanding-first-freeze.md`).
- Make `operation_first` the **default** Deep Project Intelligence path; `full` Phases 0–11 opt-in only; auto-select critical operations and proceed (no staged confirmation); I1/I2 remain optional helpers.
- Add a single post-install master prompt as the primary path in `kit-guide-ar.html` §4, `INSTALLATION.md` Step 6, `docs/GUIDE.md`, and `docs/usage.md`; rebuild `docs/kit-guide-ar.pdf`.
- Refresh `kit-guide-ar.html` / `docs/kit-guide-ar.pdf` with clearer install steps (prerequisites → clone → mac/Windows install → Reload → verify) and the new universal-understanding + proof-report workflow.
- After `/project-intelligence` and `/deep-project-intelligence`, require a developer proof report on disk (`docs/project-context/project-intelligence-report.md` or `docs/deep-analysis/project-understanding-report.md`) and a Cursor chat summary: docs written, coverage numbers with denominators, evidence, and remaining gaps — never “project fully understood” just because the scan finished.
- Upgrade `/deep-project-intelligence` into a universal project understanding engine (Phases 0–11): project profile, lifecycle/middleware registries, runtime and business-to-code gates, multi-dimension coverage, evidence claim schema, framework adapters, and an independent auditor that may reopen and downgrade false completions. `inventory.py` / `discover.py` behavior unchanged. Phase map: old Step 0→Phase 0; old 1–2→Phase 0–1; old 3→Phases 2–8; old 4–6→Phase 9; old 7→Phase 10; old 8–9→Phase 11 (see `reference.md` §1.2).
- Raise `/project-intelligence` and `/deep-project-intelligence` to a team-grade documentation bar: required Behavior and module sections, `domain-glossary.md` / glossary-and-status catalog, `history-evidence.md`, onboarding deliverables (`getting-started.md`, lifecycles, screens/jobs/reports catalogs, `change-playbooks.md`), and `comprehension-test.md` with a measured score that never claims 100% understanding.
- Align `documentation-standards`, `engineering-workflows`, and `documentation-engineer` with the team-grade file set; keep README links across `--refresh` via the manual marker; strengthen safety Hard Rules and AC tests.

## 1.1.0 - 2026-12-06

- Add Project Intelligence: a read-only scanner and skill that write `docs/project-context/` and leave application source unchanged.
- Add `docs/project-context/projects.md`, a short card that names each frontend and backend folder so later tasks open only the folders in the request.
- Add one file per project under `docs/project-context/projects/` listing the entry points and routes in that folder, and require the agent to write the behavior those files show without inventing rules.
- Plan Implementation follows the superpowers brainstorming skill before any application edit.
- After the design is accepted, write it to `docs/specs/<task-slug>.md` with numbered acceptance criteria, each naming its check. Implement, Review Code, and Verify check the criteria, and a criterion with no check is a high finding.
- Add `deep-project-intelligence` (`SKILL.md`, `reference.md`, and deterministic `inventory.py`) for exhaustive multi-phase codebase reverse engineering and reconciling zero, one, two, or more existing documentation sources into `docs/deep-analysis/` and `docs/unified/` with batch checkpoints and `docs/project-context/` integration.
- Implement Feature delegates each specialist through a fresh subagent and orchestrates shared work in order, parallel work only when the tasks do not share files.
- Show an Engineering Kit by Mo Elshaer banner when the macOS or Windows installer starts.
- Replace the task and bug samples with shorter, filled prompts for a real invoice change.
- Choose the project folders from the Behavior files instead of asking the user to name them.
- Make every agent and the engineering workflow read the project card and Behavior files before other code, and follow the source when those notes disagree.
- Block a task push until this session has a passing test or narrowest build and a code review with no critical or high finding.
- Install a repository pre-push hook so a terminal `git push` runs the recorded test again and blocks when the review does not match that commit.
- Add an Arabic operating guide at `docs/kit-guide-ar.pdf`.
- Follow a controller into the service and stored procedure it calls, and record stock, tax, and ledger effects only from the files that were opened.
- Restyle the Arabic operating guide with colored sections and numbered steps.
- Keep every discovered route and SQL procedure in the context files, and search the repository before a behavior line is left UNKNOWN.
- Follow whatever language and database the repository already uses, and detect Go, PHP, Python, Java, Ruby, and Rust manifests.
- When one repository calls a file that is not inside it, read that file from a sibling project folder one parent level up, and edit the sibling only when the task changes that effect.
- Apply the delivery lifecycle, Clean Code, and SOLID on every change, through the control flow and naming the open file already uses.
- After the first install, `git pull` in the kit repository installs the kit again. Reload Cursor after the pull.
- Project Intelligence finishes every project file. It writes that file's behavior before opening the next project, and a later run continues files that are still unread.
- When two copies of an area exist, record which client, host, and database project the files connect. Open each called method body before leaving it unread.
- Read frontend routes, the screen each route opens, and the API call that screen makes.
- Put the Arabic operating guide HTML at the repository root as `kit-guide-ar.html`.
- Learn any project from its files. Do not assume a business domain or a framework.
- Describe the kit in general language. The operating guide does not name a framework or a design slogan.
- The machine install is for any project. The public install steps no longer ask you to choose a stack.
- Copy a public service address, keep secrets out, and do not finish while a called method body is still unopened.
- Add a machine installer for macOS and Windows, with a manifest, upgrade, verification, and uninstall of kit-owned files only.
- Add `engineering-workflows`, `documentation-engineer`, and `performance-reviewer`.
- Add requestable rules for engineering practice, Git, documentation, observability, and the security baseline.
- Keep the existing skills, stack rules, and specialist agents.

## 1.0.0

- Initial engineering kit: global and stack rules, skills, and subagents for existing .NET, Vue, SQL Server, Flutter, NestJS, and Next.js codebases.
