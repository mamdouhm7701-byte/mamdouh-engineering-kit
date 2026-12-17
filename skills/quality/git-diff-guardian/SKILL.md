---
name: git-diff-guardian
description: Inspects the git diff for unrelated files, drive-by edits, secrets, generated output, and contract or migration mismatches. Use before reporting a change complete, or when the user asks to check the diff. Does not rewrite code.
---

<!-- kit:mamdouh-engineering-kit -->

# Git diff guardian

The diff is the deliverable. Read it before you say the change is complete.

## Commands

Run these in the repository you changed. Do not use flags that rewrite history.

```bash
git status --short
git diff --stat
git diff --name-only
git diff
```

Include staged changes: `git diff --cached` when `git status` shows staged files. Review both.

## Flag these hunks

- A file that does not serve the requested behavior. Formatting-only hunks in otherwise untouched files count.
- Lockfiles (`package-lock.json`, `pnpm-lock.yaml`, `pubspec.lock`, `packages.lock.json`) when no package was intentionally changed.
- `bin/`, `obj/`, `dist/`, `.next/`, generated Prisma client, or scaffold the task did not ask to regenerate.
- Secrets: connection strings, tokens, private keys, `.env` contents, passwords in `appsettings*.json`. A secret in the diff is a Critical finding even if the file is gitignored and was force-added.
- A DTO, route, or procedure parameter change with no caller in the diff, or a caller change with no contract change, when those must move together.
- A migration or SQL script that drops or renames a column while the application code in the same diff still reads it.
- An offline schema change with no upgrade path.
- Commented-out code, debug logging of documents or tokens, and `TODO` left as the fix.

## Verdict

```markdown
## Verdict
[focused | split this change | remove hunks before done]

## Files
| Path | Why it is in the diff |
| --- | --- |

## Hunks to drop
- [path]: [what to restore]

## Contract and data
- [aligned or the mismatch]
```

A focused diff can still have a bug. This skill does not replace `independent-code-review`. It answers whether the diff contains only the requested change.

Do not `git add` or commit unless the user asked. Do not run `git checkout --` on a file you are unsure about. Name the hunk and let the user decide, or restore it only when you created it in this session and it is unrelated.
