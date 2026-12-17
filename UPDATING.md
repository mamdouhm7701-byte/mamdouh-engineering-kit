# Updating

Update the kit by pulling the team's repository and running the same installer again. The installer replaces only directories marked `mamdouh-engineering-kit`. It writes a new `installed-manifest.json`.

It does not change:

- other plugins
- personal skills in other folders
- Cursor user rules, including text you pasted into Customize
- an application repository's `.cursor` directory, unless you separately run `scripts/install-into-project.sh` for that repository
- agent files in `~/.cursor/agents` that do not contain the kit marker

Related: [INSTALLATION.md](INSTALLATION.md), [TROUBLESHOOTING.md](TROUBLESHOOTING.md), [UNINSTALL.md](UNINSTALL.md).

## 1. Save local kit edits

If you edited files inside your clone of this repository, commit or copy them before you pull. `git pull` will stop if those edits overlap the incoming version.

```bash
git status
```

## 2. Download the latest version

Open a terminal in the kit repository. The folder must contain `installer/` and `VERSION`.

```bash
git pull
```

Expected: Git reports the new commits, or `Already up to date.`

If `git pull` says the repository was not found or authentication failed, use the private-repository steps in [INSTALLATION.md](INSTALLATION.md).

## 3. Install over the current copy

The first install registers a `post-merge` hook in this clone. After that, `git pull` runs the installer by itself. Reload Cursor after the pull. Run the commands below when the hook is not installed yet, or when a pull did not finish the install.

macOS or Linux:

```bash
./installer/install.sh
```

Windows PowerShell:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\installer\install.ps1
```

Expected: the output ends with `Verified mamdouh-engineering-kit` and the version now stored in `VERSION`.

A folder that already belongs to this kit is replaced. A folder with the same name that is not marked with `.kit-id` is not deleted. The installer stops with `not owned by mamdouh-engineering-kit`. Move that folder aside using [TROUBLESHOOTING.md](TROUBLESHOOTING.md), then run the installer again.

## 4. Reload Cursor

Run **Developer: Reload Window**. Skills and rules from the previous copy stay in effect until you reload.

## 5. Verify

macOS or Linux:

```bash
python3 scripts/kit.py verify --cursor-home "$HOME/.cursor"
cat VERSION
```

Windows:

```powershell
python scripts\kit.py verify --cursor-home "$env:USERPROFILE\.cursor"
Get-Content .\VERSION
```

Expected: the version in the `Verified` line equals the version printed from `VERSION`.

## Project copies

A machine update does not change `.cursor` inside an application repository. If the team committed a project install, update that copy from the kit repository and review the diff before committing:

```bash
./scripts/install-into-project.sh --profile core /path/to/repo
```

Use the same profile name the team used the first time, `core` or `all`. Files that are not marked as this kit are skipped.
