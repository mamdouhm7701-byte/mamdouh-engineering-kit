# Team-grade context standard

<!-- kit:mamdouh-engineering-kit -->

The bar: a new developer who reads only `docs/project-context/` can answer what a senior on the team would answer, and the files say where they are unsure. Every statement cites a file and carries a label from `SKILL.md`. A sentence that describes behavior without a file reference does not count. "Handles X" is not an answer; say how, with the file.

## 1. What each Behavior section contains

Each file under `docs/project-context/projects/` has these parts. A part that has no content in this repository says `N/A — not present in repository`. Do not delete the heading.

1. **Purpose in business terms**, using words from `domain-glossary.md`.
2. **Entry points**: each screen, route, job, or command, then its handler, then the data it touches.
3. **Data owned**: tables, entities, or stores this project writes, and which other project reads or writes them.
4. **Business rules as implemented**: calculation order, rounding, inclusive or exclusive tax and discount, null branches, permission checks, status guards, immutability after posting. Write what the code does, not the textbook rule.
5. **Side effects**: ledger, stock, audit, outbox, cache, notifications, files, offline sync records.
6. **Failure and edge cases**: validation errors, concurrency, partial failure, retries, empty inputs.
7. **Dependents and tests**: callers, what breaks if this changes, and the test that covers it with its run command, or `no test found` with the search terms.

## 2. Extra files you write under `docs/project-context/`

Write only under `docs/project-context/`. The scanner never overwrites an agent-added file such as `domain-glossary.md`. It does regenerate `README.md` and `discovery-report.md` on `--refresh` unless those files carry `<!-- project-intelligence:manual -->`. Put that marker on `README.md` after you add links to the extra files.

| File | Content |
| --- | --- |
| `domain-glossary.md` | Terms, status and enum values, and permissions, taken from code. |
| `history-evidence.md` | What git history says about why. |
| `getting-started.md` | Prerequisites, variable names, how to build, run, and test each project. |
| `lifecycles.md` | One state machine per document or entity that has statuses. |
| `catalogs.md` | Screens, background jobs, and reports. |
| `change-playbooks.md` | The files to touch, in order, for each recurring change type. |
| `comprehension-test.md` | The self-test and its measured scores. |
| `project-intelligence-report.md` | Developer proof report: what was understood, docs written, coverage, evidence, gaps (§4). |

### 2.1 `domain-glossary.md`

The words the business uses live in the code. Extract them before you write prose. Search enums, constants, lookup and seed data, status columns and `CHECK` constraints, validation messages and exception text, UI strings and localization files (every language present), report titles, menu and route titles, role and permission names, and error codes.

Three tables:

| Table | Columns |
| --- | --- |
| Terms | term exactly as in code (each language), meaning from the code context, where defined, top three places used, label |
| Status and enum values | value, label per language, transitions in and out, who sets it, file |
| Permissions | name, where it is checked, what it gates |

Do not translate or invent a meaning. If the files do not give it, write `[UNKNOWN]`. For lookup rows that hold personal or secret data, record the column names and the row count only. Do not copy passwords, tokens, keys, or connection strings.

### 2.2 `history-evidence.md`

Use read-only git commands only. Never run `git checkout`, `reset`, `stash`, `clean`, `commit`, `push`, or any command that changes the working tree, the index, or a branch.

```bash
git log --oneline --no-merges -n 300
git log --since="12 months ago" --name-only --pretty=format: | sort | uniq -c | sort -rn | head -40
git log --follow --oneline -n 20 -- <file>
git show --stat <sha>
```

For each of the 20 most-changed files and each project, read the commit messages for that file. Open `git show --stat` for the three commits whose messages mention fix, bug, hotfix, rule, revert, or why. One row each: file or project, change count, commit (7 characters), message, what it implies. Every row is `[INFERRED]`: a commit message states intent, and the code stays the authority. Reverts and repeated fixes become "Known pitfalls" in that project's Behavior section. Do not record author emails, names, secrets, or personal data. If the directory is not a git repository, or the clone is shallow, say so in the file and skip the rows you cannot read.

### 2.3 `getting-started.md`

Prerequisites, configuration variable names (never secret values), how to build and run each project, how to run the tests, how to run database scripts, and a first-day reading order. Copy each command from the file that holds it (README, CI, Docker, package scripts, Makefile) and cite that file. Do not run install, build, migration, or start commands to write this file. A command that no file holds is `[NEEDS INVESTIGATION]`.

### 2.4 `lifecycles.md`

One state machine per document or entity that has statuses (use the status table from §2.1). Per transition: trigger, endpoint or procedure with file, who may do it, what changes (stock, ledger, totals), and what is immutable afterward. A Mermaid `stateDiagram-v2` is allowed.

### 2.5 `catalogs.md`

Three tables, each `N/A — not present in repository` when empty:

- **Screens**: route or screen, component file, API calls, permission, backend handler, tables touched.
- **Jobs**: scheduled and background jobs, queue consumers, triggers: schedule, entry file, data read and written, failure behavior.
- **Reports**: name in every language, where triggered, data source (query or procedure), parameters, permission.

### 2.6 `change-playbooks.md`

For each recurring change type that exists in the repository (for example add an endpoint, a screen, a column with its migration, a permission, a report, a job, a localized string, an offline-synced entity): the files touched in order, an existing example to copy (cited), the check to run, and the pitfalls. A playbook needs two existing examples in the repository, both cited. With one example, mark it `[INFERRED]`.

## 3. Comprehension self-test

Purpose: measure whether the documents alone carry the understanding. Write `comprehension-test.md` after every other file above exists.

1. Build the question set from `projects.md`, the Behavior sections, and `domain-glossary.md`, not from memory. At least 2 questions per project, 1 per workflow, 1 per status or enum group, 1 per permission group, and 5 about the most-changed files, and at least 15 overall. Each question has an answer that exists in the code.
2. Do not pick easy questions. At least 40% are `What-if` or trace questions that cross two or more projects. Categories: `Where`, `How`, `Why`, `What-if`, `Setup`.
3. Answer from `docs/project-context/` only. Cite the file and section. If the documents do not hold the answer, grade it `Not documented`. Do not open code to answer.
4. Verify each answer against code. Grade `Correct`, `Partly correct`, `Wrong`, or `Not documented`.
5. Fix every grade that is not `Correct`. Edit the document from the code, or mark `[UNKNOWN]` with the search terms. Log the fix next to the question.
6. Re-ask with a fresh set of at least 10 new questions per failed area. Never reuse a question. Grade again. Repeat until a fresh set is at least 90% `Correct` with no `Wrong`, or record the blocker.
7. Report the measured score:

```markdown
# Comprehension Test

| # | Category | Question | Answer from docs (file §) | Code evidence | Grade | Fix |
| --- | --- | --- | --- | --- | --- | --- |

## Scores
- First pass: <correct>/<total> (<percent>)
- Final pass (fresh set): <correct>/<total> (<percent>)
- Remaining `Not documented` or `[UNKNOWN]` items: <list>
```

State the first-pass score even when it is low. Never write `100%` understanding. The score measures this question set, not the whole repository.

## 4. Developer proof report (`project-intelligence-report.md`)

After every other deliverable exists, write `docs/project-context/project-intelligence-report.md`. Then paste a clear summary of that report into the Cursor chat reply. A file alone is not done.

### 4.1 Required sections

```markdown
# Project Intelligence Report

## What this command understood
- Projects / folders in scope: …
- Business flows and rules actually traced (with file citations): …
- What was only discovered or inferred (not verified): …

## Documentation created or updated
| Path | Created or updated | What it contains (one sentence) | Exists on disk? |
| --- | --- | --- | --- |

## Coverage (numbers)
| Dimension | Discovered | Analyzed | Traced | Verified | Unresolved | Denominator | Denominator source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Projects | | | | | | | `projects.md` / inventory |
| Behavior sections | | | | | | | `projects/*.md` |
| Entry points / routes listed | | | | | | | Behavior files |
| Domain terms / statuses / permissions | | | | | | | `domain-glossary.md` |
| Comprehension questions | | | | | | | `comprehension-test.md` scores |

Empty cells are not allowed: use `0` or `N/A` with reason.

## Important claims and evidence
| Claim | Code / config paths | Symbols | Tests | Status |
| --- | --- | --- | --- | --- |

## Still not understood or not verified
| Item | Why (search terms, missing source, live DB, etc.) | Label |
| --- | --- | --- |

## Consistency check
- [ ] Every path in the documentation table exists on disk (or is explicitly `N/A — not present in repository`).
- [ ] No claim says a flow was traced/verified without a cited path in this report.
- [ ] Coverage denominators match the listed sources.
- [ ] This report does **not** say the project is fully understood, 100% understood, or that finishing the scan equals complete understanding.
```

### 4.2 Rules

- Count only what this run actually did. Do not invent analyzed/traced/verified numbers.
- Listing every markdown file is not proof of understanding.
- Never write that the project is fully understood merely because the scan finished or every template file exists.
- The Cursor chat summary must answer: what entered scope, what was actually analyzed, which docs were written, which evidence supports the main claims, and what remains open.
