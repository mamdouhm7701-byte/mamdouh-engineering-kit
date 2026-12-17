# Contributing

Keep a change executable against an existing codebase. Do not add a package, a preferred architecture, or a generic style guide that ignores the repository being edited.

## Rules for kit files

- `SKILL.md` frontmatter must stay valid. `name` must match the folder name.
- Keep the marker `kit:mamdouh-engineering-kit` in skills, rules, and agents so the installer can update its own files and skip anyone else's.
- New always-apply rules must be listed in `GLOBAL_RULES` inside `scripts/kit.py`. Prefer a requestable rule when the guidance is not needed in every chat.
- Do not copy this kit into `~/.cursor` as part of editing it. Installation is a separate command.

## Checks

```bash
./scripts/validate-kit.sh
python3 -m unittest tests.test_discover tests.test_installer -v
```

The discovery fixtures in `tests/fixtures/` are fake applications. Their `.env` values are planted so the test can prove those values are not copied. Do not replace them with real credentials.

## Pull requests

Describe which existing skill, rule, or agent you extended and why a new file was required. Do not reformat unrelated files.
