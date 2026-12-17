# Uninstall

Uninstall removes this kit's machine install and leaves the rest of Cursor in place.

The uninstaller deletes only:

- `~/.cursor/plugins/local/mamdouh-engineering-kit` when that folder contains `.kit-id` for this kit
- `~/.cursor/skills/mamdouh-engineering-kit` when that folder contains the same marker
- files in `~/.cursor/agents` whose contents include `kit:mamdouh-engineering-kit`

On Windows those directories are under `%USERPROFILE%\.cursor`.

It does not delete other plugins, personal skills, Cursor settings, user rules, or a `.cursor` folder inside an application repository.

Related: [INSTALLATION.md](INSTALLATION.md), [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## 1. Uninstall the machine copy

From the kit repository on macOS or Linux:

```bash
./installer/uninstall.sh
```

Windows PowerShell:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\installer\uninstall.ps1
```

Expected when the kit is installed:

```text
Removed .../plugins/local/mamdouh-engineering-kit
Removed .../skills/mamdouh-engineering-kit
```

The paths are under your user profile. If you had used `--also-user-agents`, you also get a `Removed` line for each kit agent file.

If a destination is already gone, the matching line is `Not installed:`.

## 2. When uninstall refuses

If you see `Refusing to delete` and `it is not marked as this kit`, that folder uses the kit's name but does not contain this kit's marker. The script will not remove it. Rename or delete that folder yourself only after you know what it contains.

## 3. Reload Cursor

Run **Developer: Reload Window**. The kit commands should disappear from Agent chat.

## 4. Confirm it is gone

macOS or Linux:

```bash
test ! -d "$HOME/.cursor/plugins/local/mamdouh-engineering-kit" && echo "plugin removed"
test ! -d "$HOME/.cursor/skills/mamdouh-engineering-kit" && echo "skills removed"
```

Windows:

```powershell
-not (Test-Path "$env:USERPROFILE\.cursor\plugins\local\mamdouh-engineering-kit")
-not (Test-Path "$env:USERPROFILE\.cursor\skills\mamdouh-engineering-kit")
```

Expected: both `removed` lines on macOS, or `True` twice on Windows.

```bash
python3 scripts/kit.py verify --cursor-home "$HOME/.cursor"
```

Expected: verification fails because the plugin is missing. That is the uninstalled state.

## Project installs

Codex is separate. From the kit repository:

```bash
python3 scripts/kit.py uninstall-codex
python3 scripts/kit.py rollback-codex
```

`uninstall-codex` removes `~/.agents/skills/mamdouh-engineering-kit` and deletes `~/.codex/AGENTS.md` only when that file contains `kit:mamdouh-engineering-kit`. A foreign `AGENTS.md` stays. Neither command edits `config.toml`. `rollback-codex` restores the latest Codex backup written before an update.

This uninstaller does not walk your projects. If a repository contains kit files under `.cursor/` because someone ran `scripts/install-into-project.sh` and committed them, remove those files in that repository's Git history the way your team removes other committed files. Review the diff so you do not delete rules or skills that did not come from this kit.

## User rules you pasted

Text pasted into Customize → Rules → User Rules, including [docs/user-rules-fallback.txt](docs/user-rules-fallback.txt), is stored by Cursor outside the kit directories. Delete that text in Customize if you no longer want it. The uninstaller cannot see it.

## Generated project documentation

`docs/project-context/` inside an application repository was written for that application. Uninstall does not delete it. Remove it in that repository only when the team no longer wants the generated documentation.
