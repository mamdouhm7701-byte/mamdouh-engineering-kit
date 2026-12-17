# Spec: Deep Project Intelligence and Documentation Reconciliation

## Goal

Add a general-purpose `deep-project-intelligence` skill, deterministic inventory script, templates, workflow integration, documentation, and tests to `mamdouh-engineering-kit` so any repository can run exhaustive codebase investigation and multi-source documentation reconciliation alongside `docs/project-context/`.

## Current behavior

- `skills/global/project-intelligence/SKILL.md` and `skills/global/project-intelligence/discover.py` perform a single-pass structural scan and behavior extraction into `docs/project-context/` (`projects.md`, `projects/*.md`, `discovery-report.md`, `.discovery.json`).
- `skills/global/engineering-workflows/SKILL.md` (`Understand Project`) runs `project-intelligence` and uses `codebase-intelligence` for remaining `UNKNOWN` items.
- `rules/documentation-standards.mdc` scopes to `docs/project-context/**/*.md` and `agents/documentation-engineer.md` updates `docs/project-context/` unless another path is named.
- `scripts/kit.py` validates `EXPECTED_SKILLS = 23` (`skills/`), `EXPECTED_AGENTS = 9`, `SKILL.md` <= 500 lines, valid frontmatter, and kit markers.
- The kit currently has no workflow, templates, inventory/checkpoint script, or reconciliation rules for comparing zero, one, two, or more existing documentation sources against source code into `docs/deep-analysis/` and `docs/unified/`.

## Required behavior

- Add `skills/global/deep-project-intelligence/SKILL.md` (under 500 lines) defining a 9-phase workflow generalized for any technology stack and any number of existing documentation sources (`0`, `1`, `2`, or more, auto-discovered or provided explicitly by path/label):
  1. Complete source discovery (`source-inventory.md`).
  2. Deep documentation reading into an atomic knowledge catalog (`knowledge-catalog.md`).
  3. Exhaustive incremental codebase investigation across repository structure, backend, frontend, database artifacts, and infrastructure/runtime, tracking every in-scope file and symbol with explicit statuses (`Not Started`, `Discovered`, `Opened`, `Partially Analyzed`, `Fully Analyzed`, `Requires Further Investigation`, `Excluded With Reason`) and batch checkpoints.
  4. Multi-way cross-validation of each documentation source against actual implementation (`documentation-comparison.md`, `codebase-validation.md`).
  5. Undocumented codebase knowledge discovery (`gap-analysis.md`).
  6. Knowledge reconciliation classifying items (`Unique to <Source>`, `Shared`, `Complementary`, `Conflicting`, `Outdated`, `Missing from all sources`, `Discovered in source code`) without silently discarding information or resolving conflicts without evidence or human confirmation (`conflicts.md`, `traceability-matrix.md`).
  7. Unified documentation (`docs/unified/`) organized by project concepts, generated only after in-scope analysis is accounted for, keeping AI operational rules separate from explanatory project docs, and updating/linking `docs/project-context/` summaries when `docs/project-context/` exists without overwriting `<!-- project-intelligence:manual -->`.
  8. Coverage and audit (`coverage-report.md`) with separate per-source metrics targeting >= 95% preservation without manipulating the denominator (marking absent sources `N/A` when fewer than two sources exist).
  9. Final quality review (`final-audit.md`) verifying all sources, files, symbols, traces, conflicts, cross-references, and zero source edits.
- Add `skills/global/deep-project-intelligence/reference.md` defining templates, schemas, status rules, reconciliation categories, and coverage calculations for all 15 `docs/deep-analysis/*.md` deliverables and `docs/unified/`.
- Add `skills/global/deep-project-intelligence/inventory.py` using Python 3 standard library only to deterministically discover and classify files, enforce read-only source boundaries, refuse outputs outside the target repo, exclude secret files and large/binary artifacts with explicit reasons (never copying secrets), optionally scan `--doc-source <Label>=<Path>` and `--include-siblings` (one parent level up only), and persist/resume `.checkpoint.json`, `source-inventory.md`, and `file-analysis-registry.md` without losing prior analysis states.
- Integrate `deep-project-intelligence` into `scripts/kit.py` (`EXPECTED_SKILLS = 24`), `skills/global/engineering-workflows/SKILL.md`, `rules/documentation-standards.mdc`, `agents/documentation-engineer.md`, `README.md`, `docs/usage.md`, `docs/GUIDE.md`, `docs/architecture.md`, `CHANGELOG.md`, `kit-guide-ar.html`, and rebuild `docs/kit-guide-ar.pdf`.

## Acceptance criteria

- **AC-1**: `skills/global/deep-project-intelligence/SKILL.md` passes kit validation (`name` matches folder, valid YAML frontmatter, third-person description <= 1024 chars, kit marker present, <= 500 lines, valid link to `reference.md`) and uses stack-neutral, person-neutral instructions for 0..N doc sources and 9 phases.
  - Check: `./scripts/validate-kit.sh` exits 0 and prints `Validated 24 skills, 25 rules, 9 agents.`
- **AC-2**: `skills/global/deep-project-intelligence/reference.md` documents templates and required fields for `docs/unified/` and all 15 `docs/deep-analysis/` files (`source-inventory.md`, `file-analysis-registry.md`, `symbol-analysis-registry.md`, `knowledge-catalog.md`, `execution-traces.md`, `database-analysis.md`, `frontend-analysis.md`, `backend-analysis.md`, `documentation-comparison.md`, `codebase-validation.md`, `gap-analysis.md`, `conflicts.md`, `traceability-matrix.md`, `coverage-report.md`, `final-audit.md`).
  - Check: inspect `skills/global/deep-project-intelligence/reference.md` and run `./scripts/validate-kit.sh`.
- **AC-3**: `inventory.py` leaves application source files byte-identical, refuses `--output` outside the repository, classifies secret files (`.env`, keys, credentials) and binaries as `Excluded With Reason` without reading secret content, and writes accurate file counts and statuses into `source-inventory.md`, `file-analysis-registry.md`, and `.checkpoint.json`.
  - Check: `python3 -m unittest tests.test_deep_inventory -v` exits 0 (`test_ac3_*` assertions pass).
- **AC-4**: `inventory.py` supports 0, 1, and 2+ `--doc-source Label=Path` inputs, supports `--include-siblings` restricted strictly to one parent level up, preserves non-initial analysis statuses (`Opened`, `Partially Analyzed`, `Fully Analyzed`) across re-runs, flags content-modified files as `Requires Further Investigation`, and preserves `<!-- deep-analysis:manual -->` files unless `--refresh` is explicitly requested (and still keeps manual-marked files).
  - Check: `python3 -m unittest tests.test_deep_inventory -v` exits 0 (`test_ac4_*` assertions pass).
- **AC-5**: Existing validation and test suites remain green after bumping `EXPECTED_SKILLS` to 24 in `scripts/kit.py`.
  - Check: `python3 -m unittest tests.test_discover tests.test_installer tests.test_pre_push tests.test_deep_inventory -v` exits 0 (only `pwsh` check skipped on macOS if `pwsh` is absent).
- **AC-6**: `skills/global/engineering-workflows/SKILL.md`, `rules/documentation-standards.mdc`, and `agents/documentation-engineer.md` integrate `deep-project-intelligence` and `docs/unified/` / `docs/deep-analysis/` while preserving `docs/project-context/` behavior and manual markers.
  - Check: `./scripts/validate-kit.sh` exits 0 and `git diff` inspection confirms backward compatibility.
- **AC-7**: User guides (`README.md`, `docs/usage.md`, `docs/GUIDE.md`, `docs/architecture.md`, `CHANGELOG.md`, `kit-guide-ar.html`) include `deep-project-intelligence` instructions and prompts, and `docs/kit-guide-ar.pdf` is rebuilt cleanly.
  - Check: Google Chrome headless `--print-to-pdf` exits 0 and `docs/kit-guide-ar.pdf` is updated.

## Out of scope

- Modifying any application project outside this kit repository or installing the kit into `~/.cursor` during editing.
- Connecting to a live SQL/database server or executing target application builds/migrations from `inventory.py`.
- Adding external Python or Node packages.
- Committing or pushing changes without explicit user approval.

## Files expected to change

- `docs/specs/deep-project-intelligence.md` (new spec)
- `skills/global/deep-project-intelligence/SKILL.md` (new)
- `skills/global/deep-project-intelligence/reference.md` (new)
- `skills/global/deep-project-intelligence/inventory.py` (new)
- `scripts/kit.py` (`EXPECTED_SKILLS` 23 -> 24)
- `skills/global/engineering-workflows/SKILL.md`
- `rules/documentation-standards.mdc`
- `agents/documentation-engineer.md`
- `README.md`
- `docs/usage.md`
- `docs/GUIDE.md`
- `docs/architecture.md`
- `INSTALLATION.md`
- `CHANGELOG.md`
- `kit-guide-ar.html`
- `docs/kit-guide-ar.pdf`
- `tests/test_deep_inventory.py` (new)

## Risks

- Adding a heavy workflow could slow down everyday `project-intelligence` runs if the boundary is unclear; mitigated by keeping `project-intelligence` unchanged as the fast operational index and making `deep-project-intelligence` an explicit opt-in deep audit skill.
- `SKILL.md` exceeding `kit.py`'s 500-line ceiling; mitigated by placing templates, schemas, and examples in `reference.md`.
- Windows and Unix path separators inside `inventory.py`; mitigated by normalizing recorded relative paths with `.as_posix()` and keeping external `--doc-source` paths validated cleanly.
- Do not copy secrets from `.env` or credential files when indexing doc sources or config; mitigated by reusing the secret-file blocklist pattern from `discover.py`.
