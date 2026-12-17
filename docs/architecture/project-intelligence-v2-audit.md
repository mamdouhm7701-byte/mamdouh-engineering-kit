# Project Intelligence v2 — Phase 0 Architecture Audit

<!-- kit:mamdouh-engineering-kit -->

**Status:** Phase 0 APPROVED (2026-12-08) — architectural baseline for Gate B design and later implementation  
**Audit date:** 2026-12-08  
**Audited repository:** `mamdouh-engineering-kit` (workspace `/Users/moelshaer/skills`)  
**Kit version on disk:** `1.1.0` (`VERSION`; CHANGELOG still lists related work under Unreleased)  
**Method:** Inspected skill instructions, deterministic scripts, adapters, agents, workflows, specs, guides, and tests. Classification is based on **actual implementation**, not filenames alone.

---

## 1. Executive summary

The kit already contains a substantial **instruction-driven** Project Intelligence stack:

- **Fast path:** `project-intelligence` + `discover.py` → `docs/project-context/`
- **Deep path:** `deep-project-intelligence` Phases 0–11 + `inventory.py` → `docs/deep-analysis/` + `docs/unified/`
- **Safety:** read-only target app source, secret exclusion, path confinement, manual markers, multi-dimension coverage rules, independent auditor *instructions*, comprehension self-test *instructions*
- **Deterministic code (stdlib only):** inventory/checkpoint/SHA drift (`inventory.py`), structural discovery/fingerprint (`discover.py`), installer/validator (`scripts/kit.py`), contract tests

What v2 asks for that is **not** yet a production system:

1. A **machine-readable unified knowledge claim store** (hybrid JSON/YAML + Markdown) with the full claim schema (freshness, fingerprints, dependencies, verification trail).
2. A **supervised investigation orchestration loop** (gap → task → user approval → specialized agent → independent verification → registry update).
3. A **Legacy Documentation Benchmark Engine** with **no knowledge leakage** into independent discovery (Amany ~50 docs; docs **not present in this kit repo**).
4. **Claim-level incremental invalidation** (today: file SHA drift only).
5. **Scenario-based comprehension scoring** grounded in workflows, not only doc Q&A.
6. Separation of **Coverage / Confidence / Completeness** as first-class product metrics (coverage dimensions exist; confidence/completeness productization does not).

**Recommendation:** Evolve in place on top of DPI + PI. Do **not** rebuild inventory/discover/safety. Add a knowledge + orchestration layer beside existing Markdown deliverables, with backward-compatible outputs.

**Hard stop:** No Phase 1+ implementation until this audit and the implementation plan below are explicitly approved.

---

## 2. Existing architecture map

```text
┌──────────────────────────────────────────────────────────────────────────┐
│ mamdouh-engineering-kit                                           │
│                                                                          │
│  skills/global/project-intelligence/                                     │
│    SKILL.md + reference.md  ──agent──► docs/project-context/**           │
│    discover.py (deterministic) ──────► projects.md, projects/*.md,       │
│                                        discovery-report.md,              │
│                                        .discovery.json (fingerprint)     │
│                                                                          │
│  skills/global/deep-project-intelligence/                                │
│    SKILL.md Phases 0–11 + reference.md §§1–18                            │
│    adapters/* (investigation checklists after stack detection)           │
│    inventory.py (deterministic) ──────► docs/deep-analysis/              │
│         source-inventory.md                                              │
│         file-analysis-registry.md                                        │
│         .checkpoint.json (per-file seen_sha256 + status)                 │
│    agent-written (instructions only):                                    │
│         symbol-analysis-registry, knowledge-catalog, execution-traces,   │
│         database/frontend/backend analysis, reconciliation set,          │
│         evidence-registry, unresolved-investigation-register,            │
│         coverage-report, comprehension-test, final-audit,                │
│         project-understanding-report, docs/unified/**                    │
│                                                                          │
│  Related but separate:                                                   │
│    codebase-intelligence (trace before edit)                             │
│    business-logic-auditor (rule audit for changes)                       │
│    documentation-engineer (keeps docs in sync after changes)             │
│    engineering-workflows: Understand Project / Deep Reconcile Docs       │
│                                                                          │
│  Delivery agents (implementation, not PI investigators):                 │
│    backend/frontend/database/qa/security/performance/reviewer/tech-lead  │
│                                                                          │
│  scripts/kit.py — validate + install; EXPECTED_SKILLS includes both PI   │
└──────────────────────────────────────────────────────────────────────────┘
```

### 2.1 Deterministic vs agent-orchestrated boundary (critical)

| Capability | Owner today | Nature |
| --- | --- | --- |
| File walk, classify, exclude secrets, refuse out-of-repo writes | `discover.py` / `inventory.py` | Deterministic Python |
| Repo fingerprint / per-file SHA / resume | `.discovery.json` / `.checkpoint.json` | Deterministic |
| Behavior prose, symbols, traces, claims, auditor, comprehension | Agent following SKILL/reference | Instructional; not enforced by code |
| Install / kit integrity | `kit.py` + unittest contract greps | Deterministic checks of **prompt text**, not runtime analysis quality |

Most “deep understanding” capabilities in the current kit are **prompt contracts**, validated by string/presence tests (`test_universal_understanding.py`, `test_team_grade_docs.py`), not by an executable analysis engine.

---

## 3. Capability classification vs v2 requirements

Legend: **EXISTS** = implemented and usable; **PARTIAL** = present as instructions/templates/adjacent tooling but incomplete vs v2; **MISSING** = not found; **N/A** = not applicable to this kit layer.

### 3.1 Operating principles

| Requirement | Status | Evidence |
| --- | --- | --- |
| Inspect before implementing (kit culture) | EXISTS | `existing-codebase-is-the-specification`, `codebase-intelligence`, PI/DPI hard rules |
| Preserve existing PI/DPI functionality | EXISTS (constraint) | Separate fast/deep skills; universal upgrade left `inventory.py`/`discover.py` unchanged |
| Read-only target application | EXISTS | Both skills + scripts refuse app edits / out-of-repo output; secrets unread |
| Supervised autonomy (per-investigation approval) | MISSING | Once `/deep-project-intelligence` is invoked, agent proceeds through phases without per-task approval gates |
| Evidence-driven knowledge with stable claim IDs + full metadata | PARTIAL | Claim IDs in `knowledge-catalog.md` / comparison tables; §10 evidence schema; missing freshness, fingerprint linkage, dependencies as first-class registry fields, verification audit trail |
| Never fabricate DB/business rules | EXISTS (policy) | Hard rules in both skills; `[UNKNOWN]` / live-DB disclaimer |

### 3.2 Knowledge foundation (v2 Phase 1)

| Registry / store | Status | Current equivalent | Gap |
| --- | --- | --- | --- |
| Knowledge Registry (atomic claims, hybrid) | PARTIAL | `knowledge-catalog.md` (doc extracts) + prose in unified docs + §10 rows in `evidence-registry.md` | No unified claim store; Markdown-only; schema incomplete vs v2 field list |
| Evidence Registry | PARTIAL | `evidence-registry.md` template (§10) | Agent-written Markdown; no machine schema / integrity checks |
| Source Fingerprint Registry | PARTIAL | Repo fingerprint in `.discovery.json`; per-file `seen_sha256` in `.checkpoint.json` | No claim↔source fingerprint map; no symbol-level fingerprints |
| Investigation Queue | PARTIAL | `unresolved-investigation-register.md` (named, no rigid schema in reference) | Missing task ID model, priority, required agent, approval status, expected deliverables |
| Approval Decisions Registry | MISSING | not found | — |
| Agent Execution Registry | MISSING | not found | — |
| Verification Registry | PARTIAL | Auditor notes in `final-audit.md`; claim verification_status in §10 | No independent decision log with verifier identity, cited re-inspection, accept/reject trail |
| Coverage Snapshots | PARTIAL | `coverage-report.md` + proof reports | Not versioned machine snapshots; no confidence/completeness product metrics |
| Checkpoint State | EXISTS | `.checkpoint.json` + registry resume rules §1.1 | File-level only |

### 3.3 Legacy documentation benchmark (v2 Phase 2)

| Capability | Status | Evidence |
| --- | --- | --- |
| Multi-source doc ingestion + atomic claims | PARTIAL | DPI Phase 1 `knowledge-catalog.md`; `--doc-source Label=path` in `inventory.py` |
| Source version alignment (e.g. vs `D:\PLUGIN-NEW`) | MISSING | History evidence from git exists; no explicit source-version / drift classifier vs external baseline tree |
| Independent discovery without benchmark leakage | MISSING | Same agent session reads docs then code; no access boundary / separate context |
| Reconciliation classifications (v2 set) | PARTIAL | Existing: Implemented / Partially / Outdated / Incorrect / Missing / Impossible / Different Code Version + Unique/Shared/Complementary/Conflicting… | Vocab differs; map needed; no reusable “benchmark engine” package |
| Amany ~50-file collection | MISSING (in kit) | Not found under this repository; no fixture path |

### 3.4 Deep full-stack discovery (v2 Phase 3)

| Capability | Status | Evidence |
| --- | --- | --- |
| Structural discovery (projects, dirs, manifests, routes heuristics) | EXISTS | `discover.py` scan; `inventory.py` classify + siblings |
| End-to-end execution tracing | PARTIAL | `execution-traces.md` + §13; adapters runtime sections | Agent-only; no automated call-graph; quality ungated by code |
| Business rule extraction | PARTIAL | DPI Phase 7 + §14; `business-logic-auditor` skill for change work | Not a continuous extract→claim pipeline |
| Database impact analysis | PARTIAL | `database-analysis.md` template + live-DB disclaimer | Script/ORM-only by default; no mutation graph store |
| Background jobs / integrations | PARTIAL | Backend analysis + jobs-catalog + catalogs.md | Instructional |
| Failure / recovery analysis | PARTIAL | Trace error fields; module § Failure; hard rules against inventing | No dedicated failure registry |

### 3.5 Understanding gap engine (v2 Phase 4)

| Capability | Status | Evidence |
| --- | --- | --- |
| Detect missing links / incomplete workflows | PARTIAL | `gap-analysis.md`, unresolved register, Phase 10 blockers for untraced entries | No prioritized task generator with risk/criticality scoring |
| Actionable investigation tasks | PARTIAL | Unresolved items described in prose | Missing structured task schema from v2 |

### 3.6 Supervised agent orchestration (v2 Phase 5)

| Capability | Status | Evidence |
| --- | --- | --- |
| Specialized PI investigator roles (9 listed) | MISSING | Delivery agents exist; no Architecture/Frontend-Behavior/Backend-Execution/Business-Rules/DB/Integration/Jobs/Failure/Verification agents for PI |
| Approval-gated investigation workflow | MISSING | Workflows run end-to-end after user starts skill |
| Independent Verification Agent (separate context) | PARTIAL | Phase 11 auditor instructions in same skill | Same-session self-audit risk; no hard separation |

### 3.7 Independent verification (v2 Phase 6)

| Capability | Status | Evidence |
| --- | --- | --- |
| Claim-level verification statuses | PARTIAL | §10 statuses overlap but differ from v2 VERIFIED/PARTIALLY_VERIFIED/UNVERIFIED/REJECTED/CONFLICTED/STALE |
| Evidence re-inspection requirement | PARTIAL | Auditor §15 | Not enforceable; no registry of re-opened evidence checks |
| Stale detection | PARTIAL | File SHA → `Requires Further Investigation` | Not claim-level STALE |

### 3.8 Scenario-based comprehension testing (v2 Phase 7)

| Capability | Status | Evidence |
| --- | --- | --- |
| Comprehension self-test | EXISTS (instructional) | PI `reference.md` §3; DPI `reference.md` §9; contract tests require phrases |
| Scenario tests from critical workflows / benchmark | MISSING | Current tests emphasize Where/How/Why/What-if/Setup Q&A from generated docs, not sales-invoice-style end-to-end scenarios with scoring rubrics |
| Anti-easy / measured scores / never 100% understanding | EXISTS (policy) | Explicit rules + tests |

### 3.9 Coverage and reporting (v2 Phase 8)

| Capability | Status | Evidence |
| --- | --- | --- |
| Multi-dimension coverage (no single misleading %) | EXISTS (schema) | §11 + coverage-report + proof reports |
| Separate Coverage / Confidence / Completeness | PARTIAL | Coverage dimensions exist; Confidence is a claim field; Completeness not a product metric |
| Machine-readable + Markdown reports | PARTIAL | Markdown strong; JSON limited to `.discovery.json` / `.checkpoint.json` |

### 3.10 Incremental continuous intelligence (v2 Phase 9)

| Capability | Status | Evidence |
| --- | --- | --- |
| Change detection | EXISTS | Fingerprint + per-file SHA |
| Claim-to-source dependency mapping | MISSING | not found |
| Selective claim invalidation + targeted re-analysis tasks | MISSING | File row → Requires Further Investigation only |
| Checkpoint / resume | EXISTS | Inventory batch resume |

### 3.11 Installation, tests, adapters

| Capability | Status | Evidence |
| --- | --- | --- |
| Install / update / validate kit | EXISTS | `installer/`, `scripts/kit.py`, `validate-kit.sh` |
| Framework adapters | EXISTS | 10 stack adapters + generic |
| Regression / contract tests | EXISTS | `test_discover`, `test_deep_inventory`, `test_universal_understanding`, `test_team_grade_docs`, `test_understanding_reports`, installer/pre-push |
| Runtime quality tests of agent analysis | MISSING | No fixture that runs a mini-app through phases and scores claim correctness |

---

## 4. Missing capabilities (critical path)

1. **Unified Knowledge Claim Store** (JSON/YAML) with v2 fields, synced to human Markdown views.
2. **Supervised Investigation Orchestrator** + **Approval Decisions** + **Agent Execution** registries.
3. **True independent verification** (separate agent/context that re-opens cited evidence).
4. **Legacy Documentation Benchmark Engine** (ingest → requirements → blind discovery → reconcile), reusable beyond Amany.
5. **No-leakage execution boundary** between benchmark answers and discovery agents.
6. **Source-version / drift** recording when docs target a different tree/commit than the open repo.
7. **Claim-level freshness / selective invalidation** wired to source fingerprints.
8. **Scenario comprehension harness** with scoring (correctness, evidence, completeness, unknowns).
9. **PI specialist agents** (or skill roles) distinct from delivery engineers.
10. **Access to Amany documentation corpus** (external to this kit; required for Phase 2/4 validation).

---

## 5. Duplicated or overlapping functionality

| Overlap | Risk | Guidance for v2 |
| --- | --- | --- |
| PI team-grade docs vs DPI unified team-grade docs | Parallel standards; drift | Keep PI as fast index; DPI as deep store; share claim schema so both write the same IDs where possible |
| Evidence labels (`[VERIFIED]`…) vs §10 verification_status | Dual vocab | Unify mapping table; do not invent a third |
| Reconciliation verdicts vs v2 reconciliation classes | Dual vocab | Explicit alias map; preserve old labels for backward compatibility |
| `codebase-intelligence` vs DPI Phase 5 traces | Duplicate tracing guidance | Reuse as investigator procedure inside Backend/Frontend agents |
| `business-logic-auditor` vs DPI Phase 7 | Duplicate rule extraction | Reuse as Business Rules Agent procedure |
| `documentation-engineer` vs PI/DPI writers | Doc churn | Keep as post-change maintainer; orchestrator owns bulk discovery |
| `gap-analysis.md` + `unresolved-investigation-register.md` + conflicts | Three gap sinks | Fold into Investigation Queue with typed reasons; keep Markdown views |
| Comprehension tests in PI and DPI | Two scorers | One scenario engine; PI may run a reduced set |

---

## 6. Architectural risks

1. **Instruction ≠ enforcement.** Most deep capabilities can be skipped by an agent; contract tests only grep prompts. v2 risk if it adds more Markdown without machine gates.
2. **Same-session “independent” auditor.** Phase 11 cannot guarantee independence without a separate context/tool boundary.
3. **Benchmark contamination.** Current DPI Phase 1 reads docs before/alongside discovery — incompatible with v2 no-leakage rule unless reordered and isolated.
4. **Markdown-as-database.** Large registries will become unparseable/unreliable; hybrid storage is required.
5. **Phase 10 completeness gate** (“every file Fully Analyzed”) may conflict with supervised incremental investigation on large monorepos — need a deliberate policy for v2 (full vs critical-path modes).
6. **Plugin-ERP assumptions** live in stack rules/skills (`vue-erp`, `sql-server`, tenant rules) but PI/DPI are intentionally stack-neutral — keep the **engine** neutral; adapters/skills remain stack-specific.
7. **Amany + `D:\PLUGIN-NEW` unavailable in this workspace** — validation blocked until paths are provided.
8. **SKILL.md 500-line kit limit** — new orchestration must live in `reference.md`, new skills, or stdlib scripts, not inflate SKILL bodies.

---

## 7. Existing components to reuse

**Must reuse (do not rebuild):**

- `skills/global/project-intelligence/discover.py` — structural scan, fingerprint, project-context scaffolding, safety
- `skills/global/deep-project-intelligence/inventory.py` — inventory, checkpoint, SHA drift, doc-sources, siblings, secret exclusion
- DPI Phases 0–11 orchestration narrative and deliverable list
- Evidence §10 + multi-dimension coverage §11 + auditor §15 + trace §13 + business-to-code §14
- Framework `adapters/`
- Safety hard rules (read-only, secrets, no 100% understanding, manual markers)
- `engineering-workflows` Understand / Deep Reconcile entry points
- `documentation-engineer` for post-change doc hygiene
- Installer/validator/tests baseline

**Reuse with extension:**

- `knowledge-catalog.md` → feed / view of Knowledge Registry
- `evidence-registry.md` → Markdown projection of Evidence + Verification registries
- `unresolved-investigation-register.md` → Markdown projection of Investigation Queue
- `.checkpoint.json` → Checkpoint State; extend carefully without breaking resume tests
- Comprehension self-test → foundation for scenario harness
- `codebase-intelligence`, `business-logic-auditor` → specialist agent procedures

**Do not treat as PI orchestrators (wrong layer):**

- Delivery agents (`backend-engineer`, etc.) — mutate application code; wrong default for read-only intelligence work

---

## 8. Mapping: current → proposed v2 components

| v2 component | Current component | Mapping strategy |
| --- | --- | --- |
| Knowledge Registry | `knowledge-catalog.md`, unified prose, §10 claims | New `docs/deep-analysis/state/knowledge-claims.{json,yml}` (+ Markdown views); migrate schema; keep catalog as ingestion view |
| Evidence Registry | `evidence-registry.md` | Structured store + Markdown export; link `evidence_ids` on claims |
| Source Fingerprint Registry | `.discovery.json` fingerprint + `.checkpoint.json` file hashes | Extend with claim dependency index; preserve existing keys for resume |
| Investigation Queue | `unresolved-investigation-register.md`, `gap-analysis.md` | Structured queue with approval fields; Markdown remains human view |
| Approval Decisions Registry | *(none)* | New state file |
| Agent Execution Registry | *(none)* | New state file (agent, scope, times, outputs) |
| Verification Registry | `final-audit.md` reopen notes + §10 status | New append-only verification decisions; auditor writes here |
| Coverage Snapshots | `coverage-report.md`, proof reports | Snapshot JSON per run + Markdown; add Confidence & Completeness |
| Checkpoint State | `.checkpoint.json` | Keep; optionally reference knowledge epoch |
| Legacy Benchmark Engine | `--doc-source` + knowledge-catalog + documentation-comparison | New skill/scripts: ingest → requirements fixture → blind run → reconcile |
| Discovery engine | DPI Phases 2–8 + adapters | Extend instructions + optional helpers; do not replace inventory |
| Gap engine | gap + unresolved + Phase 10 blockers | Generate Investigation Queue tasks with priority |
| Orchestration | `engineering-workflows` Deep Reconcile + DPI SKILL | New supervised workflow wrapping DPI; approval gates |
| Verification Agent | Phase 11 auditor | Promote to dedicated agent + separate context rule |
| Scenario tests | comprehension-test.md | New scenario pack + scorer; keep old self-test as subset |
| Incremental engine | SHA drift → Requires Further Investigation | Add claim invalidation + targeted tasks |

---

## 9. Recommended implementation sequence

Aligned with the user’s required Step 1→5, decomposed into **small, testable increments** after approval:

### Gate A — Approve this audit (now)

No code beyond this document.

### Gate B — Architecture design (v2 Phase design doc only)

Deliverables for approval (no implementation yet):

1. Data models for the nine registries (JSON Schema / YAML examples).
2. Compatibility matrix (old Markdown deliverables remain valid).
3. Supervision state machine (pending → approved → running → verifying → accepted/rejected).
4. No-leakage protocol for benchmark runs (contexts, allowed paths, forbidden paths).
5. Metric definitions: Coverage / Confidence / Completeness.
6. Decision on Phase 10 “all files Fully Analyzed” vs critical-path mode for large repos.

### Increment 1 — Knowledge foundation (v2 Phase 1)

- Add structured claim + evidence stores under approved output dirs only.
- Bidirectional projection to existing Markdown registries.
- Schema validation tests (stdlib).
- **Preserve** discover/inventory behavior (no behavioral break).

### Increment 2 — Verification + freshness fields

- Verification decision log; STALE when fingerprint mismatches.
- Map §10 statuses ↔ v2 verification statuses.

### Increment 3 — Investigation Queue + supervised workflow

- Task schema; approval registry; wire `engineering-workflows` with explicit “wait for approval”.
- Specialist agent stubs (read-only) reusing existing skills.

### Increment 4 — Gap engine

- Generate queue items from incomplete traces, unverified claims, conflicts, stale evidence.
- Priority heuristics (criticality/risk/deps) — not undocumented-file count.

### Increment 5 — Legacy benchmark engine (requires Amany path)

- Ingest → requirements fixture.
- Blind discovery mode.
- Reconciliation with v2 classifications + drift class.
- Fixture tests with a **tiny synthetic** doc set in `tests/fixtures/` (Amany itself stays external).

### Increment 6 — Scenario comprehension harness

- Scenario templates; scoring; integrate with proof reports.

### Increment 7 — Incremental claim invalidation

- Claim↔file dependency index; targeted re-analysis tasks on change.

### Increment 8 — Final validation

- Existing regression suite green.
- New registry/approval/benchmark/scenario tests.
- Optional dry-run on a small fixture stack (`tests/fixtures/*`).

---

## 10. Assumptions and access limitations

| Item | Note |
| --- | --- |
| Amany documentation (~50 files) | **Not found** in this kit repository or via shallow home search for `*amany*`. Path must be supplied. |
| `D:\PLUGIN-NEW` source baseline | **Not accessible** from this macOS workspace. Version alignment needs a local checkout path or git remote/commit identity. |
| Plugin ERP application repos | Cursor project paths exist under `Documents/Plugin-erp*`, but were **not** opened or modified for this audit (kit-only Phase 0). |
| Runtime agent quality | Not measured by executing a full DPI run on a real ERP; audit is of kit capabilities. |
| Installed copy vs source | Audit inspected the **source kit** at `/Users/moelshaer/skills`. Installed `~/.cursor/skills/...` may lag until reinstall. |
| Packages | Constraint assumed unchanged: **stdlib only** for scripts; no new npm/NuGet/pip deps without approval. |

---

## 11. Decisions requiring user approval

1. **Proceed past Phase 0?** Approve this audit as the baseline for design.
2. **Evolution vs rebuild?** Confirm preference: **evolve DPI/PI in place** (recommended) vs new parallel skill tree.
3. **Storage layout:** Put machine state under `docs/deep-analysis/state/` (recommended) vs another approved output root?
4. **Phase 10 gate:** Keep “all in-scope files Fully Analyzed before unified docs” for deep runs, or add an explicit **critical-path / supervised incremental mode**?
5. **Specialist agents:** Add new read-only kit agents (9 roles), or encode roles as sub-skills invoked by one orchestrator agent?
6. **Verification independence:** Accept **separate Cursor subagent / fresh context** as sufficient isolation, or require a stronger boundary (e.g. tool-enforced path allowlists)?
7. **Benchmark corpus path:** Where is the Amany documentation collection, and what is the target application root for reconciliation?
8. **Source baseline for Amany:** How should `D:\PLUGIN-NEW` be represented here (path, git URL/commit, or “unknown — record drift only”)?
9. **PI fast path:** Keep `/project-intelligence` behaviorally stable (recommended), with v2 features primarily on deep/supervised path?
10. **Vocabulary migration:** Alias-map old reconciliation/evidence labels (backward compatible) vs rename in place (breaking for existing deep-analysis docs)?

---

## 12. Tests inspected (kit)

| Suite | What it actually proves |
| --- | --- |
| `tests/test_discover.py` | discover.py safety and scaffolding behavior |
| `tests/test_deep_inventory.py` | inventory checkpoint, secrets, doc-sources, siblings, SHA drift |
| `tests/test_universal_understanding.py` | Phase 0–11 prompts, adapters, evidence/coverage/auditor headings present |
| `tests/test_team_grade_docs.py` | Team-grade deliverable names and safety phrases |
| `tests/test_understanding_reports.py` | Proof-report filenames wired in skills/workflows |
| `tests/test_installer.py` / `test_pre_push.py` | Install and hook integrity |

These do **not** prove that an agent correctly traced a sales invoice or verified claims.

---

## 13. Phase 0 conclusion

The kit is **not starting from zero**. It has a credible read-only discovery + deep analysis **operating system** with strong safety and documentation contracts. It is **not yet** a self-improving, claim-centric, approval-gated Project Intelligence product with blind benchmark validation.

**Next step after approval:** produce the detailed v2 architecture design (Gate B), then implement Increment 1 only.

**Do not begin Phase 1 implementation until the user explicitly approves this audit and the decisions in §11.**
