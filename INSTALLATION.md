# Installation

This guide installs the Senior Engineering Kit on one computer. After it finishes, Cursor can use the kit in every repository you open.

You need a copy of this repository and permission to write files in your own user account. You do not need an administrator password for a normal install.

Related guides: [QUICKSTART.md](QUICKSTART.md), [UPDATING.md](UPDATING.md), [UNINSTALL.md](UNINSTALL.md), [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## Choose your host

Run the command for each desired host from the repository root. Use `python` on Windows. Append `--dry-run` to preview.

| Host | Install or update |
| --- | --- |
| Cursor | `python3 scripts/kit.py install` |
| Codex | `python3 scripts/kit.py install-codex` |
| Claude Code | `python3 scripts/kit.py install-claude` |

Claude Code loads personal skills and agents from `~/.claude/skills` and `~/.claude/agents`. Shared instructions go in `~/.claude/rules/mamdouh-engineering-kit.md`. Your `CLAUDE.md` and settings stay intact. Set `CLAUDE_CONFIG_DIR` or pass `--claude-home PATH` for a custom location. Start a new local Code session and check `/senior-engineer-workflow`. Run `python3 scripts/kit.py uninstall-claude` with the same location to remove managed entries.

The remaining steps cover Cursor.

## Prerequisites

### Supported operating systems

- macOS, using Terminal
- Windows, using PowerShell 5.1 or later
- Linux can use the same `installer/install.sh` commands as macOS. That script was not executed on Linux in this repository's test run.

The Windows script calls the same Python installer as macOS. It was not executed on a Windows machine in this repository's test run. The messages it prints come from `scripts/kit.py`.

### Install Cursor

1. Download Cursor from the official site: [https://cursor.com/download](https://cursor.com/download).
2. Install it and open it once. The first launch creates the Cursor user directory the installer looks for.
3. On macOS that directory is `~/.cursor`. On Windows it is `%USERPROFILE%\.cursor`.

### Install Git

1. Download Git from [https://git-scm.com/downloads](https://git-scm.com/downloads).
2. On Windows, accept the default option that adds Git to your PATH.
3. Close and reopen Terminal or PowerShell after the Git install.

### Install Python 3

The installer refuses to run without Python 3.

- Download it from [https://www.python.org/downloads/](https://www.python.org/downloads/).
- On Windows, enable **Add python.exe to PATH** in the installer. The Windows script looks for `python`, then `python3`, then the `py` launcher.
- On macOS, `python3` is enough. The shell script uses `python3` when it exists, and `python` otherwise.

### Permissions

- You must be able to create folders under your user account (`~` on macOS, `%USERPROFILE%` on Windows).
- Run the installer as yourself. Do not prefix it with `sudo`.
- The installer writes only under the Cursor user directory above. It does not write `~/.cursor/rules`.
- A private GitHub repository also requires access from the repository owner.

### Optional tools

These are not required by `installer/install.sh` or `installer/install.ps1`.

- [GitHub CLI](https://cli.github.com/) if your team clones private repositories with `gh`.
- An SSH key if your team uses SSH clone URLs. GitHub's instructions are at [Connecting to GitHub with SSH](https://docs.github.com/en/authentication/connecting-to-github-with-ssh).

### Verify the prerequisites

macOS or Linux, in Terminal:

```bash
git --version
python3 --version
```

Expected: one line starting with `git version` and one line starting with `Python 3.`.

Windows PowerShell:

```powershell
git --version
python --version
```

If `python` is not found, try `py --version`. Expected: the same two kinds of lines. If either command is not recognized, install that tool and open a new PowerShell window.

Confirm Cursor has been opened at least once:

```bash
test -d "$HOME/.cursor" && echo "Cursor user directory exists"
```

Windows:

```powershell
Test-Path "$env:USERPROFILE\.cursor"
```

Expected on Windows: `True`. If this is false, open Cursor once and run the check again.

## Step 1 — Clone the repository

```bash
git clone https://github.com/mamdouhm7701-byte/mamdouh-engineering-kit.git
cd mamdouh-engineering-kit
```

`git clone` downloads the repository. `cd` enters the new folder. The folder name matches the GitHub repository name, `mamdouh-engineering-kit`.

You are in the right folder when this prints `kit repository`:

```bash
test -f installer/install.sh && test -f VERSION && echo "kit repository"
```

Windows PowerShell, from the folder Git created:

```powershell
Test-Path .\installer\install.ps1
Get-Content .\VERSION
```

Expected: `True`, then a version such as `1.2.1`.

### Private repository access

GitHub will reject the clone until your account has access.

- HTTPS URL (`https://github.com/...`): Git Credential Manager opens a browser so you can sign in to GitHub, or asks for a personal access token. A GitHub account password is not accepted. Token setup is documented in [Managing your personal access tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens).
- SSH URL (`git@github.com:...`): add an SSH key to your GitHub account first, using the SSH guide linked above, then clone the SSH URL.
- GitHub CLI, when your team uses it: `gh auth login`, then clone the repository the team named.

If the error says the repository was not found, you either lack access or the URL is wrong. Ask the repository admin to grant access. Do not switch to a public copy.

## Step 2 — Install on macOS or Linux

From the kit repository:

```bash
chmod +x installer/install.sh
./installer/install.sh
```

`chmod +x` marks the installer as executable so the shell is allowed to run it. `./installer/install.sh` checks Python, validates the kit, and copies it into your Cursor user directory.

Expected output ends with these lines. The path will contain your user name instead of `YOUR_NAME`. The version must match the `VERSION` file.

```text
Validated 24 skills, 25 rules, 9 agents.
Plugin installed to /Users/YOUR_NAME/.cursor/plugins/local/mamdouh-engineering-kit
Skills installed to /Users/YOUR_NAME/.cursor/skills/mamdouh-engineering-kit
Skills were not copied into the plugin, so Cursor will not list them twice.
Project Intelligence is the project-intelligence skill. Reload Cursor, then open any repository.
Verified mamdouh-engineering-kit 1.2.1 at /Users/YOUR_NAME/.cursor
```

What was installed:

| Piece | Location |
| --- | --- |
| Rules and agents | `~/.cursor/plugins/local/mamdouh-engineering-kit` |
| Skills, workflows, and Project Intelligence | `~/.cursor/skills/mamdouh-engineering-kit` |
| Install manifest | `installed-manifest.json` inside the plugin folder |

Skills are not copied into the plugin. Cursor would otherwise list every skill twice.

## Step 3 — Install on Windows

Open PowerShell. `cd` into the cloned repository. Do not use Command Prompt for these steps.

If PowerShell prints that running scripts is disabled, set the policy for this window only and then run the installer. This does not change the policy for other users or for future windows:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\installer\install.ps1
```

You can also allow the script for a single process without changing the current window's policy:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\installer\install.ps1
```

Do not set `ExecutionPolicy` to `Unrestricted` for `LocalMachine` or `CurrentUser`. The kit does not need that.

When the policy already allows local scripts, this is enough:

```powershell
.\installer\install.ps1
```

`install.ps1` finds Python, then runs `scripts\kit.py install`. If Python 3 is missing, the script stops. It does not install Python or any other dependency. Expected output uses the same sentences as macOS. Paths are under `%USERPROFILE%\.cursor\plugins\local\mamdouh-engineering-kit` and `%USERPROFILE%\.cursor\skills\mamdouh-engineering-kit`. The last line starts with `Verified mamdouh-engineering-kit` and includes the version from `VERSION`.

## Step 4 — Verify the installation

Run this from the kit repository.

macOS or Linux:

```bash
python3 scripts/kit.py verify --cursor-home "$HOME/.cursor"
```

Windows PowerShell:

```powershell
python scripts\kit.py verify --cursor-home "$env:USERPROFILE\.cursor"
```

Expected on macOS: `Verified mamdouh-engineering-kit 1.2.1 at /Users/YOUR_NAME/.cursor`

Expected on Windows: `Verified mamdouh-engineering-kit 1.2.1 at C:\Users\YOUR_NAME\.cursor`

The version must equal the contents of `VERSION`. The folder after `at` is your Cursor user directory.

The command checks that this kit owns the plugin and skills directories, that `installed-manifest.json` matches `VERSION`, and that Project Intelligence is on disk. Confirm the separate pieces with these file checks.

macOS or Linux:

```bash
test -f "$HOME/.cursor/plugins/local/mamdouh-engineering-kit/rules/engineering-workflow.mdc" && echo "rules installed"
test -f "$HOME/.cursor/skills/mamdouh-engineering-kit/global/project-intelligence/SKILL.md" && echo "project intelligence installed"
test -f "$HOME/.cursor/skills/mamdouh-engineering-kit/global/engineering-workflows/SKILL.md" && echo "workflows installed"
test -f "$HOME/.cursor/plugins/local/mamdouh-engineering-kit/agents/principal-tech-lead.md" && echo "agents installed"
python3 -c "import json,pathlib; p=pathlib.Path.home()/'.cursor/plugins/local/mamdouh-engineering-kit/installed-manifest.json'; print(json.loads(p.read_text())['version'])"
```

Expected:

```text
rules installed
project intelligence installed
workflows installed
agents installed
1.2.1
```

Windows PowerShell:

```powershell
Test-Path "$env:USERPROFILE\.cursor\plugins\local\mamdouh-engineering-kit\rules\engineering-workflow.mdc"
Test-Path "$env:USERPROFILE\.cursor\skills\mamdouh-engineering-kit\global\project-intelligence\SKILL.md"
Test-Path "$env:USERPROFILE\.cursor\skills\mamdouh-engineering-kit\global\engineering-workflows\SKILL.md"
Test-Path "$env:USERPROFILE\.cursor\plugins\local\mamdouh-engineering-kit\agents\principal-tech-lead.md"
Get-Content "$env:USERPROFILE\.cursor\plugins\local\mamdouh-engineering-kit\installed-manifest.json" | Select-String '"version"'
```

Expected: `True` four times, then a line containing `"version": "1.2.1"`.

After you reload Cursor, open **Customize**. You should see this kit's rules, skills, and agents. Fourteen rules always apply. In Agent chat, type `/` and search for:

- `project-intelligence`
- `engineering-workflows`
- `principal-tech-lead`

Those names are the command names. The files above are what make them available.

## Step 5 — Reload Cursor

The installer tells you to reload Cursor. A window reload is enough:

1. Open the Command Palette.
2. Run **Developer: Reload Window**.

Quit Cursor completely and open it again only when Customize still does not list the kit after that reload. The installer has no separate restart command.

Do this after every install and every update.

## Step 6 — Understand the whole project (one prompt)

After Reload, open the **application** repository (not the kit). Paste **one** prompt into Agent chat. This activates Deep Project Intelligence in `operation_first`, then continues into full system understanding in the same investigation. It does not modify application source.

1. **File → Open Folder** → application repository (or the parent folder that holds sibling apps).
2. Open Agent chat (not Tab autocomplete).
3. Paste the prompt below and send it.
4. When it finishes, open `Documentation/` (architect pack). Also check the chat summary and `docs/deep-analysis/operation-backlog.md` / `execution-traces.md`.

**Use this one prompt only** for understanding (same as Arabic guide §4). Bug/feature prompts come later — they do not replace this.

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

Deep inventory (deterministic; the agent also runs this):

```bash
python3 "$HOME/.cursor/skills/mamdouh-engineering-kit/global/deep-project-intelligence/inventory.py" .
python3 "$HOME/.cursor/skills/mamdouh-engineering-kit/global/deep-project-intelligence/project_state.py" init .
```

Optional Project Intelligence scanner:

```bash
python3 "$HOME/.cursor/skills/mamdouh-engineering-kit/global/project-intelligence/discover.py" .
```

Windows PowerShell uses the same paths under `$env:USERPROFILE\.cursor\skills\...` with `python` instead of `python3`.

Expected outputs: `Documentation/` architect pack (Overview, maps, architectures, modules…), plus `docs/deep-analysis/operation-backlog.md`, `execution-traces.md`, and `project-understanding-report.md`. Project Intelligence (if used) writes `docs/project-context/`.

## Step 7 — Use the engineering kit

Open the application repository. The first understanding prompt is Step 6. For later work:

Resume understanding:

```text
/deep-project-intelligence
Resume operation_first from docs/deep-analysis/operation-backlog.md and .checkpoint.json.
Continue unfinished operations; do not restart from scratch.
```

Quick Project Intelligence index:

```text
/project-intelligence
Run Project Intelligence on this repository.
Then summarize the discovery report and list every section still marked UNKNOWN.
```

Implement a feature:

```text
/engineering-workflows
Use Plan Implementation for this change: describe the current behavior, name the files to edit, and do not edit files yet.
```

After you accept the plan:

```text
/engineering-workflows
Use Implement Feature. Apply the approved plan only.
```

Debug an issue:

```text
/engineering-workflows
Use Debug Issue. Here is the error:
paste the exception here
```

Review code:

```text
/engineering-workflows
Use Review Code on the current diff.
```

Investigate performance:

```text
/engineering-workflows
Use Investigate Performance. Here is the measurement:
paste the timing, plan, or payload size here
```

Refactor safely:

```text
/engineering-workflows
Use Refactor Safely on the function I name. Do not change its result or its public signature.
```

Review architecture:

```text
/principal-tech-lead
Plan this change across the layers it actually crosses. Do not edit files.
```

More prompts are in [docs/GUIDE.md](docs/GUIDE.md).

## Step 8 — Update

From the kit repository, download the latest commit your team published. After the first install, `git pull` runs the installer again. Reload Cursor after it. The full explanation is in [UPDATING.md](UPDATING.md). The commands below are the first install and the fallback when the pull hook is not present.

macOS or Linux:

```bash
git pull
./installer/install.sh
```

Windows PowerShell:

```powershell
git pull
powershell -NoProfile -ExecutionPolicy Bypass -File .\installer\install.ps1
```

Then use **Developer: Reload Window**. Run the verify command from Step 4. The version in the `Verified` line should match `VERSION`.

The installer replaces only the two directories it owns. Personal skills, other plugins, Cursor user rules, and a project's own `.cursor` files stay in place.

## Step 9 — Uninstall

The full explanation is in [UNINSTALL.md](UNINSTALL.md).

macOS or Linux:

```bash
./installer/uninstall.sh
```

Windows PowerShell:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\installer\uninstall.ps1
```

Expected: a `Removed` line for the plugin directory and a `Removed` line for the skills directory. Reload Cursor afterward.

This deletes kit-owned copies only. It does not delete unrelated Cursor settings, and it does not delete a `.cursor` directory inside an application repository.

## When a local plugin is hidden

Some Enterprise accounts hide local plugins until an administrator enables **Allow Local Plugin Imports**. Skills still load from the user skills directory.

Until plugins are allowed:

1. Paste [docs/user-rules-fallback.txt](docs/user-rules-fallback.txt) into Customize → Rules → User Rules.
2. Install the agents into the user agents folder:

```bash
./installer/install.sh --also-user-agents
```

Windows:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\installer\install.ps1 --also-user-agents
```

Leave `--also-user-agents` off once the plugin loads, or each agent appears twice. Prefer the plugin copy.

A team that commits the kit with an application can install it into that repository instead:

```bash
./scripts/install-into-project.sh --profile core /path/to/repo
```

Use `--profile all` when the team wants every kit file committed in that repository. Review the diff before committing it. Details are in [README.md](README.md).
