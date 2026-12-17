---
name: project-memory
description: Recovers and updates lightweight per-project memory for session continuity. Use when a session starts, the user says continue the last task or show project progress, or meaningful work just finished. Reads only the files the task needs and never stores secrets.
---

<!-- kit:mamdouh-engineering-kit -->

# Project memory

Keep one project's facts inside that repository. Never copy business rules, task history, configuration, or secrets from another project.

## Recover

Read, in this order, and stop when the task is answered:

1. An existing handoff: `HANDOFF.md`, `docs/HANDOFF.md`, or `docs/kit-memory/HANDOFF.md`.
2. An existing index: `docs/project-context/projects.md`, `PROJECT_MAP.md`, `Documentation/REPOSITORY_MAP.md`, or `AGENTS.md`.
3. Existing task or test files: `TASKS.md`, `TEST_STATUS.md`, or the same names under `docs/kit-memory/`, when the user asks for progress or tests.
4. Existing business docs: `BUSINESS_RULES.md`, `docs/project-context/business-domains.md`, `docs/project-context/business-workflows.md`, or `docs/kit-memory/BUSINESS_RULES.md`.

Do not open `docs/deep-analysis/` or scan the repository unless those files are missing and the task cannot proceed. Do not search a neighboring project unless the user explicitly authorizes that search.

## Record

Create `docs/kit-memory/` only when the project has no equivalent handoff, task list, decision log, test status, project map, or business-rules file. If an equivalent file already exists, update that file and do not create a duplicate.

After meaningful work, update only what changed:

- `HANDOFF.md`: last completed task, current state, recommended next step, and files touched.
- `TASKS.md`: open and completed items.
- `DECISIONS.md`: an engineering decision and its reason.
- `TEST_STATUS.md`: commands actually run, results, and `NOT RUN`.
- `BUSINESS_RULES.md`: a rule only after its source is named. Label `documented`, `implemented`, `conflict`, or `unknown`.
- `PROJECT_MAP.md`: a path that was added, removed, or found wrong.

Keep each file short. Do not write `.env` values, tokens, passwords, connection strings, or customer personal data. A key name is allowed. A secret value is not.

## Continue

"Continue the last task" means read the handoff and resume the named next step. Do not restart discovery.
