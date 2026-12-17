---
name: engineering-report
description: Writes the completion report for the current change, including files modified, commands actually run, and remaining risks. Use when the user asks for a completion report, a handoff, or /engineering-report.
disable-model-invocation: true
---

<!-- kit:mamdouh-engineering-kit -->

# Engineering report

Write the completion report for the work in this conversation. Do not start new work.

1. Read `git status --short` and `git diff` (and `git diff --cached` when files are staged).
2. List only files this change touched.
3. Use the test commands and output already produced in this session. If none were run, write `NOT RUN` and the reason. Do not predict a pass.

## Report

- What changed
- Why it changed
- Files modified
- Tests executed and their actual results
- Remaining risks
- Manual steps, or "none"
