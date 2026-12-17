---
name: qa-intelligence
description: Plans and judges manual, API, Selenium, regression, and business-scenario tests, and classifies failures. Use when the user asks to test a module, analyze failed tests, prepare a bug report or user story, or fix confirmed application bugs or automation issues only. Does not invent results or call an application defect confirmed without evidence.
---

<!-- kit:mamdouh-engineering-kit -->

# QA intelligence

Use the repository's existing tests, data, fixtures, and runners. Do not add Selenium, an API client, or a test framework that is not already present. Do not change an unrelated test or module.

## Scope

Match the request:

- Manual, black-box, happy path, negative, edge, smoke, sanity, regression, end-to-end, or business scenario: design or execute only the named module.
- API testing: use the existing HTTP tests or a documented request. Prove the contract from the implementation before asserting it.
- Selenium or other UI automation: use the project's existing page objects and waits. A locator failure is not automatically an application defect.
- GitHub Actions: read the failed workflow log that is already available. Do not rerun a remote workflow unless asked.
- Azure DevOps bugs and user stories: use the text the user provided or a file already in the repository. Do not invent a work-item id.

Run targeted tests first. Run a broader regression only when the change touches shared code or the user asks.

## Failure class

Put every failure in exactly one class:

- `confirmed application defect`: reproduced, expected result stated, actual result observed, and the application path identified.
- `automation defect`: the test, locator, wait, assertion, or test code is wrong.
- `environment failure`: service down, browser, network, permission, or dependency missing.
- `test data problem`: missing, stale, or wrong fixture data.
- `unverified`: evidence is insufficient.

Do not report a confirmed application defect from a guess, a single flaky run, or a screenshot you did not inspect.

## Fix boundary

- "Fix confirmed application bugs only": change application code only for failures classed `confirmed application defect`.
- "Fix automation issues only": change test code only for failures classed `automation defect`.
- Leave environment and test-data failures as reports unless the user asks to repair them.

## Report

State the module, the cases, the command or manual steps, the class of each failure, and what was `NOT RUN`. A bug report names expected, actual, evidence, and class. A user story names the actor, the goal, and acceptance criteria that a test can check.
