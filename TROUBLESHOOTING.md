# Troubleshooting

Find the symptom, apply the solution, then run the verification step. Installation details are in [INSTALLATION.md](INSTALLATION.md).

The messages quoted below are the messages `scripts/kit.py` and the installer scripts print.

## Cursor not detected

Symptoms: the installer exits with `Cursor installation not found. Install Cursor and open it once, or rerun with --force.`

Possible cause: Cursor is not installed, or it has never been opened, so `~/.cursor` (Windows: `%USERPROFILE%\.cursor`) does not exist and the Cursor application was not found.

Safe solution:

1. Install Cursor from [https://cursor.com/download](https://cursor.com/download).
2. Open Cursor once, then close the installer terminal and run it again.

```bash
./installer/install.sh
```

Windows:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\installer\install.ps1
```

Use `--force` only when you know Cursor is installed and detection still failed:

```bash
./installer/install.sh --force
```

Verification: `python3 scripts/kit.py verify --cursor-home "$HOME/.cursor"` prints `Verified mamdouh-engineering-kit`. On Windows, use `python` and `--cursor-home "$env:USERPROFILE\.cursor"`.

## Git not installed

Symptoms: `git: command not found` on macOS, or `git is not recognized` on Windows. `git clone` never starts.

Possible cause: Git is missing, or the terminal was opened before Git was added to PATH.

Safe solution: install Git from [https://git-scm.com/downloads](https://git-scm.com/downloads). On Windows, include Git in PATH. Open a new terminal.

Verification: `git --version` prints `git version`.

## Python not installed

Symptoms: `Python 3 was not found on PATH`, or Windows prints `Python was not found; run without arguments to install from the Microsoft Store`.

Possible cause: Python 3 is missing. On Windows the `python` command is often a Store shortcut, not a real install. `installer/install.ps1` installs Python 3.12 with winget when that happens. This manual install is for a machine where winget cannot run.

Safe solution:

1. Install Python 3 from [https://www.python.org/downloads/](https://www.python.org/downloads/). Turn on **Add python.exe to PATH**.
2. Open Settings, then Apps, then Advanced app settings, then App execution aliases. Turn off `python.exe` and `python3.exe`.
3. Close PowerShell and open it again.

Until that is done, this uses the Python launcher when it exists:

```powershell
py -3 .\scripts\kit.py install
```

Run that from the kit folder, for example `D:\plugin-engineering-kit`.

Verification: `py -3 --version` or `python --version` prints `Python 3.`.

## Permission denied

Symptoms: `Permission denied` when you run `./installer/install.sh`, or the installer cannot create a folder under your home directory.

Possible cause: the script is not executable, or the command was run with a user who cannot write to the Cursor directory. `sudo` is the wrong fix.

Safe solution:

```bash
chmod +x installer/install.sh
./installer/install.sh
```

Run it as your own user, from the kit repository. On Windows, if the error is about script execution rather than the file system, use the execution-policy section below.

Verification: the install ends with `Verified mamdouh-engineering-kit`.

## PowerShell execution policy

Symptoms: PowerShell says the script cannot be loaded because running scripts is disabled on this system.

Possible cause: the machine policy blocks `.ps1` files. The kit script does not change that policy.

Safe solution: allow scripts for one process only.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\installer\install.ps1
```

Or, inside the current window, for this window only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\installer\install.ps1
```

Do not set `LocalMachine` or `CurrentUser` to `Unrestricted`.

Verification: the same `Verified mamdouh-engineering-kit` line. Closing the window restores the previous process policy.

## Missing rules, skills, agents, or workflows

Symptoms: the verify command succeeds, but Customize does not list the kit, or `/project-intelligence` and `/engineering-workflows` do not appear.

Possible cause: the window was not reloaded, or an Enterprise account hides local plugins. Skills do not depend on the plugin. Rules and agents do.

Safe solution:

1. Run **Developer: Reload Window**.
2. If rules and agents are still missing, ask an admin to enable **Allow Local Plugin Imports**, or follow the fallback in [INSTALLATION.md](INSTALLATION.md) under "When a local plugin is hidden".
3. Confirm the files are on disk. On macOS:

```bash
test -f "$HOME/.cursor/skills/mamdouh-engineering-kit/global/project-intelligence/SKILL.md" && echo "skill file present"
test -f "$HOME/.cursor/plugins/local/mamdouh-engineering-kit/rules/engineering-workflow.mdc" && echo "rule file present"
```

On Windows, `Test-Path` those same locations under `$env:USERPROFILE\.cursor`.

Verification: both checks print their success line, and after a reload `/project-intelligence` is listed in Agent chat.

## Project Intelligence command unavailable

Symptoms: Agent chat does not offer `project-intelligence`, or the agent says it cannot find the skill.

Possible cause: the skills directory is missing, Cursor was not reloaded, or the chat is Tab autocomplete rather than Agent chat.

Safe solution: rerun the installer, then **Developer: Reload Window**. Open Agent chat in the application repository and paste:

```text
Run Project Intelligence on this repository.
```

If the slash command is still missing, run the scanner from that application repository:

```bash
python3 "$HOME/.cursor/skills/mamdouh-engineering-kit/global/project-intelligence/discover.py" .
```

Windows:

```powershell
python "$env:USERPROFILE\.cursor\skills\mamdouh-engineering-kit\global\project-intelligence\discover.py" .
```

Verification: the command prints `Project context written to` or `No structural change`, and `docs/project-context/discovery-report.md` exists in the application repository.

## Incorrect installation paths

Symptoms: you looked in `~/.cursor/rules` or inside the plugin's `skills` folder and found nothing.

Possible cause: those are not the destinations this installer uses.

Safe solution: look only in these directories.

macOS:

```text
~/.cursor/plugins/local/mamdouh-engineering-kit
~/.cursor/skills/mamdouh-engineering-kit
```

Windows:

```text
%USERPROFILE%\.cursor\plugins\local\mamdouh-engineering-kit
%USERPROFILE%\.cursor\skills\mamdouh-engineering-kit
```

Rules and agents are in the plugin directory. Skills, including `global/project-intelligence` and `global/engineering-workflows`, are in the skills directory.

Verification: the verify command in [INSTALLATION.md](INSTALLATION.md) step 4 prints `Verified`.

## Existing configuration conflicts

Symptoms: `exists and is not owned by mamdouh-engineering-kit. Refusing to replace it.`

Possible cause: a folder with the kit's name already exists and does not contain this kit's `.kit-id` file. The installer will not delete it.

Safe solution: move that folder aside, then install again. Do this only after you confirm the folder is not one you still need.

macOS:

```bash
mv "$HOME/.cursor/plugins/local/mamdouh-engineering-kit" "$HOME/.cursor/plugins/local/mamdouh-engineering-kit.aside"
./installer/install.sh
```

If the message names the skills directory instead, move that directory the same way. Other plugins and personal skills are not named `mamdouh-engineering-kit` and are left alone.

Verification: install prints `Verified`, and the `.aside` folder is still available if you need to compare it.

## Installation or upgrade failures

Symptoms: `git pull` reports a merge conflict, the installer stops before `Verified`, or an upgrade prints the ownership error above.

Possible cause: local edits in the kit clone conflict with the team's commits, or a previous partial copy is not marked as this kit.

Safe solution:

1. In the kit repository, inspect `git status`. Do not discard teammates' work. If the conflict is only in a file you did not mean to edit, restore that file from the team's branch and pull again.
2. Run `./installer/install.sh` again. An owned install is replaced. An unowned directory is handled in the previous section.
3. Personal skills in other folders, Cursor user rules, and application `.cursor` directories are not replaced.

Verification: `python3 scripts/kit.py verify --cursor-home "$HOME/.cursor"` prints `Verified` and the version from `VERSION`.

## Documentation generation failures

Symptoms: discovery prints `Refusing to write outside the repository`, no `docs/project-context` folder appears, or the report is full of `[UNKNOWN]`.

Possible cause:

- `--output` pointed outside the application repository. The scanner refuses that path.
- The command ran in the wrong folder.
- `[UNKNOWN]` means the scanner did not invent a business rule. It is not a failed install.

Safe solution:

1. `cd` to the application repository root. The folder should contain the application, not only this kit.
2. Run the `discover.py` command from the "Project Intelligence command unavailable" section, with `.` as the repository.
3. Read `docs/project-context/discovery-report.md`. Ask the agent to fill the `UNKNOWN` sections from the source files, still writing only under `docs/project-context/`.

If you accidentally generated `docs/project-context/` inside the kit clone, delete that generated folder. It is not part of the kit source.

Verification: `discovery-report.md` exists in the application repository, and application source files are unchanged.
