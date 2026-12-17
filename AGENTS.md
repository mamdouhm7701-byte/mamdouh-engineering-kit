# Kit repository

This repository is the source for the Mamdouh Engineering Kit, adapted from Mohamed Elshaer's MIT-licensed plugin-engineering-kit. It is not an application.

When you change a skill, rule, or agent:

- Keep `SKILL.md` frontmatter valid. `name` must match the folder name.
- Keep the marker `kit:mamdouh-engineering-kit` in the body so the installer can update its own files and skip anyone else's.
- Keep `rules/core-session.mdc` as the only `alwaysApply` rule.
- Do not add a package, a new architecture, or a generic style guide.
- Run `./scripts/validate-kit.sh` before you finish.
- Do not copy the kit into `~/.cursor` or `~/.codex` while editing it. Installation needs a separate explicit approval.
