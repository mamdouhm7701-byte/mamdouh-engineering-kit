---
name: project-intelligence
description: Analyzes the open repository and writes docs/project-context without modifying application source. Use when the user asks to run Project Intelligence, map a project, refresh project context, or recover project knowledge.
---

<!-- kit:mamdouh-engineering-kit -->

Resolve bundled scripts relative to this loaded SKILL.md. Substitute its actual directory for Cursor example paths on other hosts. Keep the repository as working directory.

# Project Intelligence

Discover the repository that is open. Write documentation only. The application source stays untouched. For exhaustive architecture, middleware, runtime, business-to-code, and independent audit depth, run `deep-project-intelligence` (Phases 0–11); this skill stays the fast `docs/project-context/` index.

## Run the scanner first

From the repository root, run the `discover.py` that ships with this skill.

Machine install:

```bash
python3 "$HOME/.cursor/skills/mamdouh-engineering-kit/global/project-intelligence/discover.py" .
```

On Windows, `python` is acceptable when `python3` is not on PATH. The same script path uses `%USERPROFILE%\.cursor\skills\mamdouh-engineering-kit\global\project-intelligence\discover.py`.

Project install:

```bash
python3 .cursor/skills/project-intelligence/discover.py .
```

Pass `--refresh` only when the user asked to regenerate kit-authored documents. A file that contains `<!-- project-intelligence:manual -->` is never overwritten.

If the script exits because the output path is outside the repository, stop. Do not pick another directory.

## Then write the behavior the scanner could not know

Open every file under `docs/project-context/projects/`. Finish all of them. Do not stop after the first business flow. Write that file's Behavior section before opening the next project, so a later run can continue from the files still unread.

For each file:

1. Read the entry points and routes listed in that file. Open the screen, command, or handler each one loads, then open the file that code calls, including a file outside the project folder. The project may be any language. Do not assume a framework or a business domain.
2. Replace the Behavior section from the files you opened. Record what those files do. Each statement cites a file and is `[VERIFIED]`.
3. Before a procedure, route, or effect is marked `[UNKNOWN]`, search the repository for its name and open every match, including `.sql` outside the project folder. If that search finds no file, do not search neighboring project folders unless the user explicitly authorizes that search. When authorized, search only the children of the parent directory that contain a manifest or a `.git` directory, open the match, and cite its path. Do not search above that parent. `[UNKNOWN]` is allowed when the authorized search finds no file, or when neighboring search was not authorized. Say the search term. A procedure that exists only in a live database, with no script in those folders, stays `[UNKNOWN]` because this command does not connect to a database.
4. When two projects contain the same area, open the host startup, the client config, the deployment files, and the database project the host references. Record which client calls which host, and which database project that host uses, only from those files. Search those files before writing that the choice is unknown, and cite the search terms. Copy a public service address from config or from `.env`. Do not copy passwords, tokens, keys, or connection secrets. For those, record the key name only.
5. Open the body of every called function before writing its behavior. A listed route, job, or method whose body was not opened means this pass is not finished. Do not stop after one sample file when a folder contains many of the same kind. If the implementation is only in an external package and the repository has no source for it, name the package and say the source is not here. When one file reads data, search the repository for the file that writes it. Open the startup or composition root and record how the program loads its parts. If no explicit registration exists, say the search terms. For a duplicate or backup tree, search for a reference to it. If nothing references it, say that and cite the search.

Do not copy behavior from a project this code does not call.

Open `docs/project-context/discovery-report.md` and every other section marked `UNKNOWN`.

For business domains, workflows, permissions, and risk, read the implementation. Record only what the files show.

- `[VERIFIED]` means you opened the file and the statement is in it.
- `[INFERRED]` means several files support it and you say what is still unconfirmed.
- `[UNKNOWN]` means the files you opened do not answer it.
- `[NEEDS INVESTIGATION]` means you need a database, a runtime, or a person.

Do not invent endpoints, tables, procedures, roles, or business rules. Do not turn a folder name into an architecture.

## Raise the documents to team grade

Follow [reference.md](reference.md). The goal is that a new developer who reads only `docs/project-context/` can answer what a senior on the team would answer.

1. Write each Behavior section with the seven parts in `reference.md` §1. A statement with no file reference does not count.
2. Extract the domain language from code before writing prose: enums, status values, validation messages, UI and localization strings in every language, report titles, and permission names. Write `domain-glossary.md` (`reference.md` §2.1). Do not translate or invent a meaning.
3. Read git history with read-only git commands only and write `history-evidence.md` (`reference.md` §2.2). Label every row `[INFERRED]`. Do not record author emails or secrets.
4. Write `getting-started.md`, `lifecycles.md`, `catalogs.md`, and `change-playbooks.md` (`reference.md` §2.3–§2.6). Copy commands from files and cite them. Do not run install, build, migration, or start commands to write them.
5. Run the comprehension self-test in `reference.md` §3 and write `comprehension-test.md`. Answer from `docs/project-context/` only, grade against code, fix each miss, and re-ask a fresh set. Report the measured first-pass and final-pass scores. Never write `100%` understanding.
6. Write `docs/project-context/project-intelligence-report.md` (`reference.md` §4): what was understood, every doc created/updated with a one-line description, coverage numbers with denominators and sources, important claims with evidence, and what remains unknown. Run the consistency checklist in that file. Then paste a clear summary of the report into the Cursor chat reply — a file alone is not done. Never say the project is fully understood merely because the scan finished or every template file exists.

Add each new file to `docs/project-context/README.md`. Put `<!-- project-intelligence:manual -->` at the top of that README so `--refresh` keeps the links.

## Where you may write

Create or update files only under `docs/project-context/`.

You may update a generated file. The next scanner run keeps your edits because the file hash no longer matches the generated copy. Add `<!-- project-intelligence:manual -->` at the top when a human section must survive `--refresh`.

## Where you must not write

Do not modify application source, tests, package manifests, lockfiles, migrations, SQL objects, environment files, or CI config. Do not run migrations. Do not connect to a database. Do not print secret values. Git is read-only: never run a git command that changes the working tree, the index, or a branch. If a file looks secret, name it and skip its contents.

The scanner already skips `.env` and key material. Do not copy passwords, tokens, keys, or connection secrets from those files. A public service address may be copied so the client-to-host link is recorded.

## Incremental runs

When the script prints `No structural change`, do not rewrite documents that already have a filled Behavior section. A file whose Behavior section still says `Behavior was not read`, or that names a route, job, or method as not opened, is unfinished. Open it and write that section. Also edit a section the user says is stale.

When the script lists added or removed paths, update the documents those paths affect. Leave preserved files in place.

## Before other work uses this context

1. Read `docs/project-context/projects.md` and each project's Behavior section before other code. Choose the folders the request touches by matching the request to those Behavior sections. State the folders and cite the Behavior file. Open those folders only. Do not open a neighboring project unless the user explicitly authorizes that search.
2. Read the chosen project files again before opening more code.
3. Inspect the implementation before proposing a change.
4. Trace shared code before editing it.
5. Keep behavior that the user did not ask to change.
6. Update the affected project-context file when the change alters architecture or a business rule. Do not record an assumption as verified.

## Done when

- `docs/project-context/discovery-report.md` exists.
- `.discovery.json` records `toolkitVersion` and `discoveredAt`.
- Every business statement is labeled.
- Each file under `docs/project-context/projects/` has a Behavior section written from the files it cites. Every route and entry point listed in that file was opened, and the body it calls was opened, or the note says the search term or the external package that has no source here. A note that only lists unopened methods is not done. The scanner placeholder remains only when those files could not be opened.
- `domain-glossary.md`, `history-evidence.md`, `getting-started.md`, `lifecycles.md`, `catalogs.md`, `change-playbooks.md`, `comprehension-test.md`, and `project-intelligence-report.md` exist under `docs/project-context/`, each either filled from the files or marked `N/A — not present in repository` where that applies.
- `comprehension-test.md` states the first-pass score and the final-pass score as measured, and lists the remaining `Not documented` items.
- `project-intelligence-report.md` passes its consistency checklist, and the Cursor chat reply includes a readable summary of that report (what was understood, docs written, coverage, evidence, remaining gaps).
- A source-file hash outside `docs/project-context/` is unchanged by this command.
- The final note lists documents written, documents preserved, and questions still marked UNKNOWN. It does not claim the project is fully understood.
