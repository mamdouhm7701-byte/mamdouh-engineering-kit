---
name: engineering-workflows
description: Use only for an explicitly requested delivery workflow, implementation plan, requirements analysis, release preparation or terminal push gate. Select just the requested section.
---

<!-- kit:mamdouh-engineering-kit -->

# Engineering workflows

Follow scoped project rules. Read only relevant handoff or index entries and affected code. Never inspect sibling repositories without explicit permission. Work directly unless delegation is explicitly requested and permitted. If optional tools or skills are absent, use local evidence and existing commands. Never bypass required checks or approvals.

## Understand Project
Use project-intelligence only for requested mapping. For explicit deep reconciliation use deep-project-intelligence. Default `operation_first`, incremental on resume and full only on explicit request. Preserve original docs and application code.

## Analyze Requirements
Trace the relevant entry point. Separate implemented rules from assumptions and unresolved decisions.

## Plan Implementation
Map goals to affected files, risks and checks. For planning alone return the plan without edits. Use an existing applicable spec. Write one only when requested or required by project rules, recording scope, current behavior, acceptance checks and risks. Preserve approved criteria.

## Implement Feature
Use senior-engineer-workflow for multi-step changes. Proceed within authorized scope without a separate planning round. Verify each requirement. No implicit hook installation, commit or push.

## Debug Issue
Reproduce safely and isolate the first failure. Use production-debugging for incidents. Never retry an uncertain mutation.

## Review Code
Use independent-code-review against requirements and any relevant spec. Check changed lines, authorization, tenant boundaries, inputs, secrets and regression coverage. Cite evidence and disclose unverified criteria.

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
Check the diff, tests, secrets, migration order and compatibility. Update affected existing docs only. Require explicit authorization for commits and pushes. Block push until relevant tests pass and review of the current commit has no critical or high findings. Respect stricter project gates.

## Terminal push gate

Copy the `pre-push` file only when the user explicitly asks to install that hook. If a `pre-push` hook exists without `kit:mamdouh-engineering-kit`, stop and do not overwrite it. If the marker is present, replace the file. Mark it executable on macOS and Linux. Do not change git config.

Only for an explicitly authorized gate, after relevant tests actually run and pass with exit 0, write `.git/engineering-kit-test-command` as one line: that exact command. Do not write it for a failing or skipped test.

For that gate only, after the commit exists and Review Code reports no critical or high finding, write `.git/engineering-kit-review` with three lines: `git rev-parse HEAD`, `0`, and `0`. Do not write those zeros when a critical or high finding exists. A new commit makes the file stale until Review Code runs again.

`git push` from the terminal runs the hook. The hook runs the recorded test command again and blocks the push when the review does not match that commit.
