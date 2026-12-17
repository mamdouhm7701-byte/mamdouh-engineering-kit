# Spec: Universal Project Understanding Engine (Approach A)

## Goal

Upgrade `deep-project-intelligence` (with light `project-intelligence` / workflow wiring) into an evidence-driven universal project understanding engine that investigates architecture, lifecycle, middleware, runtime, business rules, security, tests, and operations — without turning `inventory.py` into an analysis engine or weakening existing safety gates.

## Current behavior

- `project-intelligence` runs `discover.py` then fills Behavior + team-grade files under `docs/project-context/`.
- `deep-project-intelligence` runs `inventory.py` then nine agent phases skewed to documentation reconciliation; middleware/bootstrap/runtime/business-to-code are mentioned but not gated; Phase 9 audits its own output; coverage has ~10 metrics; evidence labels are four tags only.
- `inventory.py` / `discover.py` provide deterministic inventory, SHA drift, checkpoints, secrets, symlink/path safety, and manual markers.

## Required behavior

1. Rephase `deep-project-intelligence` to **Phase 0–11** as orchestration only; detail lives in `reference.md` and `adapters/`.
2. Add universal project classification (type, domain, languages, architecture style) with `Not Applicable` / `Unknown` when evidence is missing — never force ERP/web.
3. Mandate bootstrap/lifecycle and middleware/framework-component investigation when applicable (registration, order, scope, short-circuit, failure) via templates in `reference.md`.
4. Mandate runtime execution traces with an adaptive sequence; untraced in-scope entry points block completion.
5. Strengthen symbol relationships (calls, injects, registers, authorizes, reads/writes) in instructions and symbol registry guidance.
6. Add business process / business rule / business-to-code deliverables when applicable.
7. Extend evidence model with Claim structure and statuses including `Potential Gap` and gated `Missing / Not Implemented`.
8. Extend coverage to separate denominators (file, symbol, architecture, runtime, middleware, DB, API, security, business process/rule, testing, ops, evidence); forbid a single misleading overall %.
9. Add framework adapters under `adapters/` selected after stack detection; include generic fallback.
10. Phase 11 is an independent auditor that may reopen and downgrade false completions.
11. Keep team-grade module sections, glossary, history, onboarding, and comprehension self-test (moved to Phase 10–11 timing).
12. Do not change `inventory.py` or `discover.py` behavior. No new packages. No parallel skill.

## Acceptance criteria

- **AC-1**: `SKILL.md` defines Phases 0–11, stays ≤ 500 lines, keeps Hard Execution Rules (read-only git, no secrets, no install/build/migration/start, never `100%` understanding), links `reference.md` and `adapters/`, and does not edit `inventory.py`/`discover.py`.
  - Check: `./scripts/validate-kit.sh`; `tests.test_universal_understanding`; line count assert.
- **AC-2**: `reference.md` defines evidence claim schema, multi-dimension coverage, middleware registry template (15 investigation questions), runtime trace template, business-to-code template, independent auditor reopen/downgrade rules, and adaptive deliverable list (N/A when absent).
  - Check: `tests.test_universal_understanding`.
- **AC-3**: `adapters/` contains `README.md` (selection rules) plus adapters for aspnet-core, nestjs, laravel, django, fastapi, spring, flutter, react-nextjs, go, and generic; each lists bootstrap, middleware/pipeline, and runtime-trace starting points as investigation prompts not assumptions.
  - Check: `tests.test_universal_understanding`.
- **AC-4**: Team-grade §5–§9 remain; comprehension runs in Phase 11 after Phase 10 docs; `tests.test_team_grade_docs` updated for 12 phases and new timing phrase.
  - Check: both test modules pass.
- **AC-5**: `engineering-workflows` Deep Reconcile Docs and `documentation-engineer` reference Phases 0–11 / universal understanding deliverables; `project-intelligence` states deep understanding uses `deep-project-intelligence`.
  - Check: greps in `tests.test_universal_understanding`.
- **AC-6**: Existing inventory/discover/installer/pre-push suites stay green; guides/CHANGELOG mention universal understanding / Phases 0–11 without claiming 100% understanding.
  - Check: validate-kit + unittest suite including new tests.
- **AC-7**: No commit/push in this task unless the user explicitly requests it.

## Out of scope

- New deterministic analysis mega-script; live database/production access; new npm/NuGet/pip packages; weakening checkpoint/SHA/secret/manual safety; inventing business requirements; claiming universal completeness.

## Files expected to change

- `docs/specs/universal-project-understanding.md` (this file)
- `skills/global/deep-project-intelligence/SKILL.md`
- `skills/global/deep-project-intelligence/reference.md`
- `skills/global/deep-project-intelligence/adapters/*` (new)
- `skills/global/project-intelligence/SKILL.md` (pointer only)
- `skills/global/engineering-workflows/SKILL.md`
- `agents/documentation-engineer.md`
- `tests/test_universal_understanding.py` (new)
- `tests/test_team_grade_docs.py` (phase/timing updates)
- `CHANGELOG.md`, `README.md`, `docs/usage.md`, `docs/GUIDE.md`, `kit-guide-ar.html`, `docs/kit-guide-ar.pdf` as needed

## Risks

- Phase renumbering breaks stale external notes that cite “Phase 7/9”; mitigate by documenting the map in CHANGELOG and reference.
- SKILL.md length creep past 500; mitigate by keeping detail in reference/adapters.
- Agents may still skip hard middleware traces; mitigate with auditor reopen rules and contract tests on required phrases.
