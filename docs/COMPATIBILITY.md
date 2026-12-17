# Compatibility

Checked against the Cursor install on this machine and the current Cursor docs.

- Cursor version: `3.22.12` (`3a92974361033b2051526321308c2740fe5912c0`, arm64)
- Docs reviewed: rules, agent skills, subagents, plugins, and the plugins reference

## What this kit uses

| Feature | Format this kit uses | Where Cursor loads it |
| --- | --- | --- |
| Skills | `SKILL.md` with `name` and `description`. Folder name matches `name`. | `~/.cursor/skills/` and `.cursor/skills/`. Nested folders are discovered. |
| File-scoped skills | `paths` list in frontmatter | Surfaced when a matching file is in context |
| Explicit skill | `disable-model-invocation: true` on `engineering-report` only | Runs when you type `/engineering-report` |
| Rules | `.mdc` with `description` and `alwaysApply`. File rules also set `globs`. | Project `.cursor/rules/`, or a Cursor plugin `rules/` directory |
| Subagents | `.md` with `name`, `description`, `model: inherit`, and `readonly` | Plugin `agents/`, project `.cursor/agents/`, or `~/.cursor/agents/` |
| Plugin | `.cursor-plugin/plugin.json` with `name` | `~/.cursor/plugins/local/<name>/` after Developer: Reload Window |

`model: inherit` is intentional. The kit does not pin a model id that this Cursor build may not offer.

## Project Intelligence and Windows

Project Intelligence is a skill plus `discover.py`. The machine installer copies it with the other skills, so it is available in every opened repository. The script writes only `docs/project-context/` inside that repository.

`installer/install.ps1` targets the same `%USERPROFILE%\.cursor` layout Python uses for `Path.home()`. A Windows install was not executed in the macOS test run. The script is a thin wrapper around `scripts/kit.py install`.

## Why rules are not copied to `~/.cursor/rules`

Cursor discovers `.cursor/rules` by walking upward from the opened project. A home-folder `~/.cursor/rules` is not a reliable global loader: it is not the documented user-rules store, it does not appear in Customize, and it is skipped when the project is outside your home directory. Account User Rules are plain text in Customize and have no frontmatter or globs.

The supported way to ship file-based rules outside a single repository is a Cursor plugin. `scripts/install-macos.sh` copies this kit to `~/.cursor/plugins/local/mamdouh-engineering-kit`. The copy includes rules and agents. It does not include skills.

## Why skills are installed separately

`~/.cursor/skills/` is the user skill directory Cursor discovers, and it is the directory Cloud Agent skill sync uploads. Putting the same skills inside the plugin as well would list each skill twice. The plugin manifest therefore has no `skills` path, and the installer does not copy a `skills/` directory into the plugin.

## Why the installer copies instead of symlinking

Cursor skips a symlink in `~/.cursor/plugins/local` when the target is outside that folder. A symlink from the local-plugin folder to this repository would not load. The installer copies. After you pull kit changes, run `scripts/install-macos.sh` again and reload the window.

## Subagents

Creating a skill does not create a subagent. The roles are agent files in `agents/`. The desktop app loads them from the installed plugin. The project installer also copies them to `<repo>/.cursor/agents/`, which is what the CLI and cloud agents read.

`~/.cursor/agents/` on this machine is empty. The default installer leaves it empty so the plugin and the home folder do not register two copies of the same role. If a local plugin cannot load, run:

```bash
./scripts/install-macos.sh --also-user-agents
```

That copies only kit-marked agent files and skips any agent file you already created.

`readonly: true` on the lead, security reviewer, and independent reviewer blocks edits. The backend, frontend, database, and QA roles can edit or run commands, and their prompts limit what they may change. QA does not patch production code.

## Cloud agents, CLI, and Enterprise

- Local plugins are not the cloud-agent skill path. Enable Sync Skills for Cloud Agents if you want the user skills in the cloud, or run `install-into-project.sh` and commit the repo's `.cursor` directory.
- Sync covers `~/.cursor/skills/` only. Rules and subagents still need the plugin locally or a project install.
- Hosted cloud agents and the CLI do not read `~/.cursor/agents`. Use a project install for those.
- On Enterprise, local plugin imports are off until an admin enables Allow Local Plugin Imports. Use the project installer until that is on.

## Formats this kit does not create

- `.cursorrules` (obsolete)
- Plain `.md` files inside a rules directory (Cursor ignores them)
- A fake `rules.json` or agent manifest
- Edits to Cursor user settings, `~/.cursor/argv.json`, or `skills-cursor`

## Rule weight

Fourteen rules are `alwaysApply: true`: the engineering rules, including tenant validation, the workflow rule, and engineering practice. The tenant rule tells the agent not to invent `TenantId` when the repository has none. Engineering practice applies the delivery lifecycle, Clean Code, and SOLID through the open file. Stack rules attach by glob or by description, so a Flutter file does not receive the Vue rule.

You can set any plugin rule to Manual in Customize if a rule is too noisy for a repository.
