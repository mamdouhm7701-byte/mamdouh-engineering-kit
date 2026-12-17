# Spec: Team-Grade Documentation From the Scan Prompts

## Goal

Raise the documentation produced by `/project-intelligence` and `/deep-project-intelligence` so a new developer who reads only the generated documents can answer what a senior on the team would answer, and so the kit measures that claim instead of asserting it.

## Current behavior

- `skills/global/project-intelligence/SKILL.md` (93 lines) writes `docs/project-context/` and a free-form Behavior section per project. It has no required content for those sections, no domain-language extraction, no history evidence, no onboarding documents, and no check that the documents answer real questions.
- `skills/global/deep-project-intelligence/SKILL.md` (108 lines) and `reference.md` (227 lines) produce `docs/deep-analysis/` and `docs/unified/`. The `docs/unified/` list in `reference.md` §4 has architecture, modules, API, rules, workflows, integrations, security, configuration, infrastructure, conventions, risks, and troubleshooting. It has no glossary, status catalog, lifecycles, getting-started, screen/job/report catalogs, or change playbooks. There is no step that reads git history and no step that tests whether the finished documents are enough.
- The kit's own limit applies: it never claims `100%` unless every in-scope file is verified.

## Required behavior

Add these without changing the existing 9 phases, the status values, or `inventory.py`:

1. **Quality bar per module document.** Each `docs/unified/modules/<name>.md` has nine fixed sections, each cited to a file or marked `[UNKNOWN]` with the search terms.
2. **Domain language and status catalog.** Terms, enum/status values (with transitions), and permissions are extracted from code (enums, constants, lookup data, validation messages, UI and localization strings in every language present, report names, role and policy names) into `docs/unified/glossary-and-status-catalog.md`. No invented meaning. No personal or secret data from lookup rows.
3. **History evidence.** Read-only git commands feed `docs/deep-analysis/history-evidence.md`. Findings are `[INFERRED]`. No author emails, secrets, or personal data.
4. **Onboarding deliverables** under `docs/unified/`: `getting-started.md`, `lifecycles.md`, `screens-catalog.md`, `jobs-catalog.md`, `reports-catalog.md`, `change-playbooks.md`. Each is `N/A — not present in repository` when the repository has no such thing. Commands are copied from files with their source cited. Install, build, and migration commands are not run.
5. **Comprehension self-test** in `docs/deep-analysis/comprehension-test.md`: a question set sampled from the registries, answered from the generated documents only, graded against code, fixed, and re-asked with a fresh set. The report states the measured first-pass and final-pass scores. It never states `100%` understanding.
6. `project-intelligence` gets a self-contained `reference.md` with the same standard at project-context size, and its own `docs/project-context/` file names.
7. Guides carry the new prompt text and file list.

## Acceptance criteria

- **AC-1**: `deep-project-intelligence/reference.md` defines the nine module sections (§5), the domain-language catalog (§6), the history evidence procedure (§7), the six onboarding deliverables (§8), and the comprehension self-test (§9); `SKILL.md` stays under 500 lines, keeps 9 phases, and points to them from Phases 3, 7, and 9.
  - Check: `./scripts/validate-kit.sh` exits 0 and `python3 -m unittest tests.test_team_grade_docs -v` passes.
- **AC-2**: `project-intelligence/SKILL.md` links to its own `reference.md`, which defines the required Behavior content and the extra `docs/project-context/` files; writes stay under `docs/project-context/`.
  - Check: `./scripts/validate-kit.sh` exits 0 and `tests.test_team_grade_docs` passes.
- **AC-3**: Safety statements are present in both skills: read-only git commands only, no author emails or secrets, no install/build/migration commands run, no `100%` understanding claim.
  - Check: `tests.test_team_grade_docs` asserts each statement.
- **AC-4**: Every file named in the `docs/unified/` list in `reference.md` §4 for the new deliverables is also named in `SKILL.md` Phase 10 or in `reference.md` §8, and `final-audit` (§3.14) checks the glossary, history evidence, getting-started, and comprehension test.
  - Check: `tests.test_team_grade_docs`.
- **AC-5**: README, `docs/usage.md`, `kit-guide-ar.html`, and `CHANGELOG.md` carry the updated prompts and file list; `docs/kit-guide-ar.pdf` is rebuilt.
  - Check: `grep` for the new file names in those files; the PDF build exits 0.
- **AC-6**: The existing test suite still passes.
  - Check: `./scripts/validate-kit.sh && python3 -m unittest tests.test_discover tests.test_installer tests.test_pre_push tests.test_deep_inventory tests.test_team_grade_docs`.

## Out of scope

- No change to `discover.py` or `inventory.py`. The new documents are written by the agent from the skill's instructions.
- No new package, no live database connection, no commit or push without explicit approval.
- No guarantee of complete understanding. The kit reports the measured score.
