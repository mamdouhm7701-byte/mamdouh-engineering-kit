Arabic README: [README.ar.md](README.ar.md). Personal adaptation of the MIT-licensed original kit. Installation is not authorized until explicitly approved.

# Senior Engineering Kit

A toolkit for Cursor, Codex and Claude Code for changing an existing system without inventing a new architecture, and for learning a repository before changing it.

The engineering rules follow the code that is open. Stack skills for ASP.NET Core, Vue 2.7, SQL Server, Flutter, NestJS, and Next.js are used only when those files are present. Any other language stays on the libraries already in the repository.

Current version: `1.2.1`, recorded in [VERSION](VERSION).

Choose your host in the [installation guide](INSTALLATION.md).

## Start here

| Guide | Use it when |
| --- | --- |
| [QUICKSTART.md](QUICKSTART.md) | You want the install and a first discovery in one sitting |
| [INSTALLATION.md](INSTALLATION.md) | You are installing on macOS or Windows for the first time |
| [UPDATING.md](UPDATING.md) | A new version of the kit has been published |
| [UNINSTALL.md](UNINSTALL.md) | You want to remove only this kit |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | An install, reload, or discovery command failed |
| [kit-guide-ar.html](kit-guide-ar.html) | Arabic operating guide in the repository root |
| [docs/kit-guide-ar.pdf](docs/kit-guide-ar.pdf) | The same Arabic guide as a PDF |

Compatibility notes for Cursor's loader are in [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md). Prompt examples are in [docs/GUIDE.md](docs/GUIDE.md).

## Features

- Machine install: rules, skills, and subagents for every project opened in Cursor.
- **Understand a project with one prompt** (`/deep-project-intelligence`, default `operation_first`): map the repo, select critical operations, trace UI→API→DB/jobs/side effects, then write a Principal-Architect-style pack under `Documentation/` — including a five-file Module Pack per major module (`README`, `DOMAIN`, `API_AND_UI`, `WORKFLOWS`, `INTEGRATION`) — plus resume files under `docs/deep-analysis/`, without editing application source.
- Optional Project Intelligence quick index into `docs/project-context/`.
- Optional `Mode: full` documentation campaign (Phases 0–11) when you ask for it explicitly.
- Engineering workflows for plan → implement → review → terminal push gates.
- Safe upgrades and uninstall of kit-owned files only.

Success criterion: open a new repository, run the one understanding prompt, and get deep operational understanding without staged confirmations. See [docs/architecture/understanding-first-freeze.md](docs/architecture/understanding-first-freeze.md). The Arabic guide makes this explicit in §4: [kit-guide-ar.html](kit-guide-ar.html) / [docs/kit-guide-ar.pdf](docs/kit-guide-ar.pdf).

## Architecture

```text
Cursor user directory
  plugins/local/mamdouh-engineering-kit/   rules and subagents
  skills/mamdouh-engineering-kit/          skills, including Project Intelligence

Opened repository
  docs/project-context/                           written only by Project Intelligence
  docs/deep-analysis/ and docs/unified/           written by Deep Project Intelligence when invoked
```

Rules and subagents load from the local plugin. Skills load from the user skills directory, which is also what Cloud Agent skill sync uploads. The same skill is not copied into both places.

Project Intelligence is the `project-intelligence` skill plus `discover.py` beside it. After one machine install it is available in every repository. A team that cannot use a local plugin can instead commit a project install under `.cursor/`. The commands are in [INSTALLATION.md](INSTALLATION.md).

## Repository structure

```text
INSTALLATION.md     step-by-step install for macOS and Windows
QUICKSTART.md       short setup
UPDATING.md         safe upgrade
UNINSTALL.md        remove kit-owned files
TROUBLESHOOTING.md  install and discovery failures
kit-guide-ar.html   Arabic operating guide
installer/          install.sh, install.ps1, uninstall scripts
skills/             skill source, including project-intelligence
rules/              Cursor rules
agents/             subagents
scripts/kit.py      validate, install, uninstall, verify, project install
tests/              installer tests and discovery fixtures
docs/               compatibility, prompts, architecture, contribution
```

The group folder under `skills/` is not part of the skill name. `skills/global/project-intelligence/SKILL.md` is the skill `project-intelligence`.

## Supported operating systems

- macOS, with Python 3 on PATH
- Windows, with Python 3 on PATH and PowerShell 5.1 or later
- Linux uses the same `installer/install.sh` path as macOS

The Windows script was not executed on a Windows machine in this repository's test run. It calls `scripts/kit.py`, which is the installer the macOS script runs. See [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## Install into a repository

The machine install already works for any project. Use this only when a team commits kit files inside one application. It writes only under `<repo>/.cursor/` and skips files that are not already part of this kit.

```bash
./scripts/install-into-project.sh --profile core /path/to/repo
```

`core` is enough for any project. `--profile all` copies every kit file into that repository. A skill is used only when the open project already has the matching files.

The one-time machine install for a developer is [INSTALLATION.md](INSTALLATION.md), not this project copy.

## Security

- Project Intelligence does not read `.env` contents, private keys, or credential files into documentation.
- The installer does not print secrets and does not write `~/.cursor/rules`.
- Do not commit environment files, tokens, or a discovery report that someone pasted secrets into.
- The kit does not connect to a database and does not run application migrations.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/contribution.md](docs/contribution.md).

## What the rules will not do

They do not replace a code review, a test run, or a database backup. They do not apply to Cursor Tab. They do not authorize a new dependency or a schema change. The tenant rule does not add `TenantId` to an application that has none.

## Install

macOS or Linux:

```bash
git clone https://github.com/mamdouhm7701-byte/mamdouh-engineering-kit.git
cd mamdouh-engineering-kit
./installer/install.sh
```

Windows PowerShell:

```powershell
git clone https://github.com/mamdouhm7701-byte/mamdouh-engineering-kit.git
cd mamdouh-engineering-kit
powershell -NoProfile -ExecutionPolicy Bypass -File .\installer\install.ps1
```

Then run **Developer: Reload Window** in Cursor.

## Use the kit

1. Install once ([INSTALLATION.md](INSTALLATION.md) or [QUICKSTART.md](QUICKSTART.md)), then **Developer: Reload Window**.
2. Open the application folder (or the parent folder that holds sibling apps).
3. Paste **one understanding prompt** (same as Arabic guide §4). Do not use the bug/feature prompts for first understanding.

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

Read `Documentation/` first (architect pack), then the chat summary / `docs/deep-analysis/` resume files. More prompts: [docs/GUIDE.md](docs/GUIDE.md).

### After understanding — bug or task

Bug. Replace the bug text only.

```text
/engineering-workflows
Use Debug Issue.
Bug: describe the wrong result.
Read docs/project-context/projects.md and each Behavior section.
Choose the folders this bug touches, cite the Behavior file, and open those folders only.
Trace the behavior from the entry the user hits to the code that produces it.
Name the files, then make the smallest fix in the folders you chose.
Keep the current API response compatible.
```

New task. Replace the task text only. This step writes a plan and does not edit code.

```text
/engineering-workflows
Use Plan Implementation.
Follow the superpowers brainstorming skill.
Task: describe the change.
Read docs/project-context/projects.md and each Behavior section.
Choose the folders this task touches, cite the Behavior file, and open those folders only.
Ask one question at a time.
Propose 2 or 3 approaches, then write the plan.
Name the files, the risks, and what must stay compatible.
After I accept the design, write it to docs/specs/<task-slug>.md with numbered acceptance criteria, and name the check for each one.
```

After you accept the plan:

```text
/engineering-workflows
Use Implement Feature.
Apply the approved plan only. Read docs/specs/<task-slug>.md first and implement only what it names.
Delegate each specialist in a fresh subagent.
Run them one at a time when they share files, and together when they do not.
Run the narrowest existing test and paste the command and exit code.
Commit only if I ask.
Do not push.
```

After the change:

```text
/engineering-workflows
Use Review Code on the current diff.
Check the folders chosen for this task, the API contract, and any tenant or branch filter the code already uses.
```

Push from the terminal is the same gate. `git push` runs the test command again and blocks when the review is not for that commit.

```text
/engineering-workflows
Prepare the terminal push.
Install the kit pre-push hook into .git/hooks/pre-push.
After the test exits 0, write .git/engineering-kit-test-command as that command.
After this commit is reviewed with no critical or high finding, write .git/engineering-kit-review for this commit.
Do not push if either file is missing.
```
