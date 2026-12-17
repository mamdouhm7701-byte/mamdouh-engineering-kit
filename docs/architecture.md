# Architecture

The kit is one product with two independent parts.

## Engineering kit

`scripts/kit.py` validates the source tree and copies it into Cursor's user directories.

- Rules and subagents go to the local plugin because that is the supported way to load file rules outside a single repository.
- Skills go to `~/.cursor/skills/` because Cursor discovers skills there and Cloud Agent sync uploads that directory.
- `installed-manifest.json` lists the files from the last install and the toolkit version from `VERSION`.
- `.kit-id` marks a directory the uninstaller is allowed to delete.

Global rules that always apply tell the agent to follow the repository, keep the diff small, preserve contracts, report tests it actually ran, and apply the delivery lifecycle, Clean Code, and SOLID through the file that is open. Stack rules attach by file type. `git-conventions`, `documentation-standards`, `observability`, and `security-baseline` attach when the task matches their description.

Those rules cover clean code, SOLID, architecture, security, performance, errors, logging, API and database changes, tests, review, refactoring, Git, and documentation as checks against the current code. They do not add a second, generic style guide that would override the repository.

Existing skills and the seven original subagents stay. `documentation-engineer` updates project context. `performance-reviewer` reports a performance finding and does not edit. `engineering-workflows` points each delivery step at the skill that already owns it.

## Project Intelligence

`skills/global/project-intelligence/discover.py` is a read-only scanner with no third-party dependencies.

- It may create and update files only under `<repo>/docs/project-context/`.
- It refuses an output path outside the repository.
- It does not execute the application, install packages, run migrations, or connect to a database.
- It does not read `.env`, private keys, or credential files. Example environment files contribute key names only.
- Statements are labeled. Business rules stay `[UNKNOWN]` until a person or the agent verifies them from source.
- `.discovery.json` stores the toolkit version, the last run time, a fingerprint of the source files, and the hash of each generated document.
- A document whose hash no longer matches the generated hash is preserved on the next run.

The skill tells the agent to run that script, then to edit only `docs/project-context/` when it fills business sections from code it has read.

## Deep Project Intelligence

`skills/global/deep-project-intelligence/inventory.py` extends that read-only approach for exhaustive codebase audits and multi-source documentation reconciliation (`0`, `1`, `2+` doc sources, with optional `--doc-source` and `--include-siblings`).

- It writes only under `<repo>/docs/deep-analysis/` (`source-inventory.md`, `file-analysis-registry.md`, `.checkpoint.json`) and refuses outputs outside the repository.
- It leaves secret files unread while still counting them explicitly as `Excluded With Reason`.
- It preserves completed analysis rows across incremental runs and flags disk-modified files as `Requires Further Investigation`.
- The `deep-project-intelligence` skill complements `docs/project-context/` by updating its verified links when `docs/unified/` is completed.

## What is intentionally not a separate tree

The source stays in `skills/`, `rules/`, `agents/`, and `scripts/` so the existing installer, validator, and project profiles keep working. `installer/` is the public entry point. Empty template documents are not shipped; the scanner creates a document only when it has something to say, plus the business files that exist to hold UNKNOWN until they are verified.
