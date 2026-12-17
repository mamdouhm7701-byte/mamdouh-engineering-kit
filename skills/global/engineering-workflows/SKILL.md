---
name: engineering-workflows
description: Runs the kit delivery workflows for understanding, deep documentation reconciliation, planning, implementation, debugging, review, refactoring, performance, production investigation, and release. Use when the user names one of these workflows or asks for the delivery sequence. Planning follows the superpowers brainstorming skill before any edit and writes the accepted design to a spec file. Implementation reads that spec, delegates each specialist through a fresh subagent, and orchestrates shared work in order.
---

<!-- kit:mamdouh-engineering-kit -->

# Engineering workflows

Use the existing skill for the work. Do not invent a second procedure. If `docs/project-context/projects.md` exists, read it and each project's Behavior section before other code. Choose the folders the request touches by matching the request to those Behavior sections. State the folders and cite the Behavior file. Open those folders only. When `docs/unified/` also exists, use it alongside `docs/project-context/` for deeper module, API, and workflow details after choosing the folders. Do not search neighboring project folders unless the user explicitly authorizes that search. When authorized, search one parent level only, cite the match, and edit that sibling only when the accepted task changes that effect.

## Understand Project

- Objective: learn the open repository without changing it.
- Context: repository root, manifests, and any existing `docs/project-context/`.
- Steps: run `project-intelligence` so each project file's Behavior section is filled from every listed entry point and route, through the code it calls, including a called file in a neighboring project only when the user explicitly authorized that search. Do not assume a framework or a business domain. Do not stop after the first flow. Write each file before opening the next. Also write the team-grade files in that skill's `reference.md` (domain glossary, history evidence, getting-started, lifecycles, catalogs, change playbooks, comprehension test). Then use `codebase-intelligence` only for a flow that Behavior still marks UNKNOWN. When the goal is exhaustive reverse engineering or reconciling existing documentation sources against the code, use `Deep Reconcile Docs`.
- Validation: discovery report exists, source files are unchanged, no project file still says `Behavior was not read` unless the note names the search that found nothing, the team-grade files exist under `docs/project-context/` (filled or `N/A — not present in repository`) with a measured comprehension score, and `project-intelligence-report.md` plus a Cursor chat summary prove what was understood, which docs were written, coverage numbers, evidence, and remaining gaps without claiming the project is fully understood.
- Deliverable: project-context documents including the team-grade set, `project-intelligence-report.md`, a chat summary of that report, and a short list of UNKNOWN items.

## Deep Reconcile Docs

- Objective: perform exhaustive, batch-checkpointed investigation and reconcile zero, one, two, or more existing documentation sources with the actual source code without editing application source.
- Context: repository root, any existing doc sources (`--doc-source`), sibling folders if called (`--include-siblings`), and any prior `docs/deep-analysis/.checkpoint.json`.
- Modes: **Default `operation_first`** — follow `deep-project-intelligence` Operation-First spine and [reference.md](../deep-project-intelligence/reference.md) §21 (auto-select critical operations, Investigation Loop, backlog for resume only). **`full`** only when the user explicitly requests a Phases 0–11 documentation campaign. **`incremental`** subsequent runs reuse valid evidence after `intelligence_index` + `check-freshness` (§21.11). Do not change PI. Kit feature work is frozen per `docs/architecture/understanding-first-freeze.md` except the incremental I1/I2 extension.
- Steps (`operation_first`): inventory (+ intelligence index) → domain/layer map → auth skim → auto-selected critical operations → Operation Investigation Loop with `operation-backlog.md` + compact `execution-traces.md` + I1 evidence → single Module Pack projection + proof report. Subsequent runs: invalidate → reinvestigate affected only. Never auto-reject claims; never self-verify; do not block on staged user confirmation.
- Steps (`full`): Phase 0 (`inventory.py`) through Phase 11 (independent auditor + `final-audit.md`). Load framework `adapters/` after classification. Run in batches and persist registries and `.checkpoint.json` after each batch. If `docs/project-context/` exists, update Behavior summaries and link to `docs/unified/` without overwriting manual files.
- Validation: multi-dimension `coverage-report.md` and `final-audit.md` report exact denominators, separate per-source preservation rates, zero application edits, honest status (never claiming 100% while files remain pending), middleware/runtime/business-to-code gates when applicable, auditor reopen/downgrade notes, the team-grade set from that skill's `reference.md` §§5–9 plus §§10–21, and `project-understanding-report.md` plus a Cursor chat summary that proves what was understood, which docs were written, coverage, evidence, and gaps without claiming the project is fully understood. In `operation_first`, also report Operation Backlog statuses and which operations meet the §21.5 predicate.
- Deliverable: for `operation_first`, the Architect Documentation Pack under `Documentation/` (§21.9) including five-file Module Packs (`README` / `DOMAIN` / `API_AND_UI` / `WORKFLOWS` / `INTEGRATION` per major module) plus `docs/deep-analysis/` resume artifacts (`operation-backlog.md`, `execution-traces.md`, `project-understanding-report.md`); for `full`, `docs/deep-analysis/` audit artifacts and `docs/unified/` when the gate is met; a chat summary; unresolved conflicts or blockers.

## Analyze Requirements

- Objective: restate the request against the current behavior.
- Context: the user request and the code that owns the behavior.
- Steps: trace the entry point with `codebase-intelligence`. Write the rule the code implements. List gaps as questions.
- Validation: every claim has a path, or it is marked not found.
- Deliverable: current behavior, requested behavior, and open questions.

## Plan Implementation

- Objective: choose the smallest change before editing.
- Context: the analyzed requirement and the Behavior sections used to choose the folders.
- Steps: follow the superpowers `brainstorming` skill before the plan. Read the project context, ask one clarifying question at a time, propose 2 or 3 approaches, and present the design. Do not edit application source and do not commit during brainstorming. After the user accepts the design, follow Spec File below, then follow `senior-engineer-workflow` through the plan. For work that crosses UI, API, and database, hand the plan to `principal-tech-lead`.
- Validation: the spec file exists and every acceptance criterion names its check. The plan names files, risks, and the check that proves it. Stop before a new dependency, a public contract break, or a schema change.
- Deliverable: a spec file in the repository and a plan with no application edits.

## Spec File

- Objective: keep the accepted design as a file in the repository, so implementation and review check the same text as the user accepted.
- Context: the design the user accepted in this conversation, and the Behavior sections that were read for it.
- Location: `docs/specs/<task-slug>.md` in the open repository. If the repository already keeps specs or design notes in another folder, use that folder and do not create a second one. Do not put it in `docs/project-context/`, which holds learned facts about the project.
- Steps: write these headings in this order: Goal (one sentence), Current behavior (the rule as the code implements it, with paths, or UNKNOWN), Required behavior, Acceptance criteria, Out of scope, Files expected to change, Risks. Number each acceptance criterion `AC-1`, `AC-2`, and so on. Each one is a yes or no statement and names the check that proves it: an existing test, a new test in the framework the repository uses, a build, or a manual step.
- Rules: write the file after the design is accepted and before the first edit. Do not add to it during implementation. If an acceptance criterion cannot be met as written, stop and ask the user. Do not change a criterion silently. Do not copy secrets, connection strings, or tokens into it.
- Validation: every criterion has a check, and no criterion says only "works correctly."
- Deliverable: the spec file path and its criteria list.

## Task delegation

Use this when an approved plan names more than one specialist, or names one specialist other than the current session.

Harness. Launch a fresh kit subagent for each specialist. The brief contains only the agent name, the project folder, the files that agent may change, the accepted plan text for that agent, and the check to run. Do not pass the rest of the chat. The agent does not edit files outside that list and does not commit unless the user asked.

Orchestration. Read the plan's specialist order. Run one agent at a time when the tasks share files, a contract, or a schema. Follow `dispatching-parallel-agents` and launch together only when the tasks share neither files nor state. After each agent returns, follow `subagent-driven-development` far enough to run `independent-code-reviewer` on that agent's diff before the next dependent task. The parent writes the final report and does not delegate it.

Kit agents for that launch: `database-engineer`, `backend-engineer`, `frontend-engineer`, `qa-engineer`. Use `security-reviewer` when the diff touches auth, queries, files, or tenant data.

## Terminal push gate

Copy the `pre-push` file only when the user explicitly asks to prepare a terminal push. If a `pre-push` hook exists without `kit:mamdouh-engineering-kit`, stop and do not overwrite it. If the marker is present, replace the file. Mark it executable on macOS and Linux. Do not change git config. Lite and standard work do not launch a subagent unless the plan names one.

After a test exits 0, write `.git/engineering-kit-test-command` as one line: that exact command. Do not write it for a failing or skipped test.

After the commit exists and Review Code reports no critical or high finding, write `.git/engineering-kit-review` with three lines: `git rev-parse HEAD`, `0`, and `0`. Do not write those zeros when a critical or high finding exists. A new commit makes the file stale until Review Code runs again.

`git push` from the terminal runs the hook. The hook runs the recorded test command again and blocks the push when the review does not match that commit.

## Implement Feature

- Objective: apply an approved plan.
- Context: the plan and the files it names.
- Steps: install the terminal push gate first. Read `docs/specs/<task-slug>.md` before any edit, and implement only the files and criteria it names. Include the `AC-n` id in each new test name where the repository's test naming allows it. Use Task delegation for every specialist the plan names. Inside a specialist, use `dotnet-backend-expert`, `vue-erp-frontend`, `nestjs-backend-architect`, `react-nextjs-engineering`, `flutter-clean-architecture`, or `sql-server-expert` only when that stack is in the folder. Otherwise follow the language and libraries already there. Database changes go to `database-engineer`.
- Validation: run `automated-testing` on the narrowest existing test. Each acceptance criterion in the spec has a check that exited 0, or is listed as NOT RUN with the reason. When the narrowest test exits 0, write `.git/engineering-kit-test-command`. Do not push from this step.
- Deliverable: the code change and the command output.

## Debug Issue

- Objective: explain a failure from evidence.
- Context: the error text, the endpoint or screen, and the stack frames.
- Steps: follow `production-debugging`. Do not raise a timeout or retry a mutation to see what happens.
- Validation: the failing frame is tied to a file that exists.
- Deliverable: cause, smallest fix, and the check.

## Review Code

- Objective: find defects in the current diff.
- Context: the diff and the requirement.
- Steps: run `git-diff-guardian`, then `independent-code-review`. Use `security-reviewer` when the diff touches auth, queries, files, or tenant data. Check each acceptance criterion in `docs/specs/<task-slug>.md` against the diff. A criterion with no code or check behind it is a high finding.
- Validation: findings cite the changed lines or the `AC-n` id. Tests you did not run are marked NOT RUN. When the reviewed commit is HEAD and critical and high are both zero, write `.git/engineering-kit-review`. Otherwise do not write a passing review file.
- Deliverable: findings by severity.

## Refactor Safely

- Objective: change structure only when the user asked, without changing results.
- Context: the function or component the user named.
- Steps: follow `safe-refactoring`.
- Validation: the public contract and the git diff show no extra files.
- Deliverable: the refactor and the diff.

## Investigate Performance

- Objective: explain a measured cost.
- Context: a plan, a trace, or a payload the user already has.
- Steps: follow `performance-engineer` and, for a screen, `frontend-performance`.
- Validation: a cache, index, or new library is not proposed without evidence and approval.
- Deliverable: the measured cost and the smallest fix.

## Investigate Production Issues

- Objective: find the owner of a production failure.
- Context: logs, the exception, and the release that contains the frame.
- Steps: follow `production-debugging`. Do not print secrets from configuration.
- Validation: the report separates what the log shows from what is still unknown.
- Deliverable: cause, blast radius, and the safest fix.

## Prepare Release

- Objective: say whether the change is ready to ship.
- Context: the diff, the tests that ran, and project-context notes for the area.
- Steps: `git-diff-guardian`, `automated-testing`, and `database-migration-reviewer` when SQL changed. Commit the spec file with the change so the accepted criteria stay in the repository. Update `docs/project-context/` (and `docs/unified/` if present) only where behavior changed. Use `engineering-report` for the final note.
- Validation: migrations are ordered, secrets are not in the diff, and unrun checks are named. Do not push unless the test exit code passed and Review Code reported no critical or high finding.
- Deliverable: release note with test evidence and remaining risk.
