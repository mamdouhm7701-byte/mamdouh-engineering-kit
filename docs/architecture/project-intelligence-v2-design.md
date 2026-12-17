# Project Intelligence v2 — Gate B Architecture Design

<!-- kit:mamdouh-engineering-kit -->

**Status:** Gate B APPROVED (2026-12-08) — design locked; implementation proceeds only by approved increment (I1, then separately I2–I8)  
**Date:** 2026-12-08  
**Baseline:** [`project-intelligence-v2-audit.md`](project-intelligence-v2-audit.md) (Phase 0 APPROVED)  
**Approved decisions:** Evolve in place; state under `docs/deep-analysis/state/`; three analysis modes; one orchestrator + `roles/*.md`; fresh Task/subagent verifier + allowlists + no leakage; configurable legacy paths; keep `/project-intelligence` stable; alias evidence/reconciliation labels; supervised **opt-in**; critical-path heuristic **+ user confirm**; stdlib `project_state.py` as Markdown projector; monotonic IDs; kit ships templates only; benchmark under DPI `benchmark/`  
**Constraint:** Target application repositories remain read-only. Kit may write only approved documentation and state paths.

Gate B approval is **not** blanket approval of I1–I8. Each increment requires its own plan approval before code changes.

---

## 1. Design goals and non-goals

### Goals

1. Evidence-driven atomic knowledge claims with machine-readable state and human Markdown views.
2. Supervised investigation: gap → task → explicit approval → role execution → independent verification → registry update.
3. Reusable legacy-documentation benchmark with blind discovery (no knowledge leakage).
4. Incremental claim invalidation when sources change.
5. Separate Coverage, Confidence, and Completeness metrics.
6. Backward-compatible PI/DPI commands, deliverables, labels, and checkpoints.

### Non-goals (this design)

- Replacing `discover.py` or `inventory.py`.
- Nine permanently installed independent kit agents.
- Live database / production system access without separate explicit approval.
- Guaranteeing 100% project understanding.
- Hardcoding Amany or Windows paths.
- Changing application source in target repositories.

---

## 2. Current component reuse map

| Component | Classification | Role in v2 |
| --- | --- | --- |
| `project-intelligence` SKILL + `reference.md` | EXISTING | Fast index path; unchanged UX (`/project-intelligence`) |
| `discover.py` + `.discovery.json` | EXISTING | Structural scan, repo fingerprint, project-context scaffolding |
| `deep-project-intelligence` SKILL Phases 0–11 | EXTENDED | Host for analysis modes + supervised loop; keep phase map |
| DPI `reference.md` §§1–18 | EXTENDED | Schemas, aliases, mode rules, state↔Markdown projection |
| `inventory.py` + `.checkpoint.json` + file registry | EXISTING | File inventory, SHA drift, resume; source of fingerprints |
| Framework `adapters/` | EXISTING | Role investigation starting points |
| Markdown deliverables under `docs/deep-analysis/`, `docs/unified/`, `docs/project-context/` | EXISTING | Human reports; projections of state where applicable |
| `knowledge-catalog.md` | EXTENDED | Doc-ingestion view / feed into Knowledge Registry |
| `evidence-registry.md` | EXTENDED | Markdown projection of Evidence Registry |
| `unresolved-investigation-register.md` | EXTENDED | Markdown projection of Investigation Queue |
| `coverage-report.md` / proof reports | EXTENDED | Human metrics; fed by Coverage Snapshots |
| `comprehension-test.md` | EXTENDED | Keep Q&A self-test; add scenario pack alongside |
| `final-audit.md` Phase 11 | EXTENDED | Summarizes Verification Registry decisions |
| `engineering-workflows` Deep Reconcile Docs | EXTENDED | Entry for v2 supervised / mode selection |
| `documentation-engineer` | EXISTING | Post-change doc hygiene (not discovery orchestrator) |
| `codebase-intelligence` | EXISTING | Procedure reused by Frontend/Backend roles |
| `business-logic-auditor` | EXISTING | Procedure reused by Business Rules role |
| Delivery agents (backend/frontend/…) | EXISTING | Out of scope for read-only PI investigation |
| `docs/deep-analysis/state/*` | NEW | Machine-readable registries |
| Orchestrator role (within DPI / workflow) | NEW | Supervised lifecycle owner |
| Role skills / role briefs (not permanent agents) | NEW | Architecture, FE, BE, Rules, DB, Integration, Jobs, Failure |
| Verification role (fresh context) | NEW (promotes Phase 11) | Independent claim verification |
| Legacy Benchmark Engine | NEW | Ingest → requirements → blind discovery → reconcile |
| Scenario comprehension harness | NEW | Workflow scenarios + scoring |
| Label alias / migration layer | NEW | Map old ↔ v2 vocab without breaking reports |
| `project_state.py` (stdlib) | NEW | Init/validate/atomic-write state; deterministic Markdown projection; ID allocation |
| Kit `state-templates/` + schema docs | NEW | Documentation templates shipped in kit; **not** pre-populated runtime state |
| `roles/*.md` under DPI | NEW | Role briefs (full content from I3+); no new `agents/` entries for PI |
| DPI `benchmark/` engine | NEW | Benchmark implementation lives here; corpora stay external/configurable |
| Stdlib validators for state JSON | NEW | Schema checks in kit tests + `project_state.py` |

**Anti-duplication rule:** Exactly one canonical JSON store per concern under `docs/deep-analysis/state/`. Markdown reports are **deterministic projections** from that store (via `project_state.py`), never independent state.

---

## 3. Proposed v2 architecture

```text
                         ┌─────────────────────────────┐
                         │  User (approvals + modes)   │
                         └──────────────┬──────────────┘
                                        │
┌───────────────────────────────────────▼───────────────────────────────────────┐
│ Orchestrator (EXTENDED: DPI skill + Deep Reconcile workflow)                  │
│  - Select mode: full | critical_path | incremental                            │
│  - Drive Phases 0–11 with mode-scoped gates                                   │
│  - Own Investigation Queue + Approval Decisions                               │
│  - Dispatch role briefs; never mutate target app source                       │
└───────┬─────────────────┬──────────────────┬──────────────────┬───────────────┘
        │                 │                  │                  │
        ▼                 ▼                  ▼                  ▼
┌───────────────┐ ┌──────────────┐ ┌─────────────────┐ ┌──────────────────────┐
│ inventory.py  │ │ Role skills  │ │ Verifier role   │ │ Benchmark engine     │
│ discover.py   │ │ (NEW briefs) │ │ (NEW; fresh     │ │ (NEW; optional run)  │
│ EXISTING      │ │ EXTENDED     │ │  context only)  │ │                      │
│               │ │ procedures   │ │                 │ │                      │
└───────┬───────┘ └──────┬───────┘ └────────┬────────┘ └──────────┬───────────┘
        │                │                   │                     │
        ▼                ▼                   ▼                     ▼
┌───────────────────────────────────────────────────────────────────────────────┐
│ docs/deep-analysis/state/   (NEW machine state; kit-written only)             │
│  run.json · fingerprints.json · claims.json · evidence.json                   │
│  claim_deps.json · investigations.json · approvals.json                       │
│  executions.json · verifications.json · coverage_snapshots.json               │
│  benchmark/ (isolated; see §9)                                                │
└───────────────────────────────────┬───────────────────────────────────────────┘
                                    │ project (Markdown views)
                                    ▼
┌───────────────────────────────────────────────────────────────────────────────┐
│ EXISTING human docs: deep-analysis/*.md · unified/** · project-context/**     │
└───────────────────────────────────────────────────────────────────────────────┘

Target app source tree ────────────────────────────────────────────── READ-ONLY
External legacy docs / sibling trees ──── READ-ONLY (configurable paths)
```

### 3.1 Analysis modes (NEW behavior on EXTENDED DPI)

| Mode | Scope | Phase 10 gate | Default when |
| --- | --- | --- | --- |
| `full` | All in-scope files from inventory | Unchanged: every in-scope file `Fully Analyzed` (or external blocker marked) before `docs/unified/` completion | **Default** Deep Reconcile / DPI (compatible with today) |
| `critical_path` | Heuristic-generated candidate files/workflows, then **explicit user confirmation** finalizes scope (+ dependency closure) | Unified docs may be partial; must list out-of-scope areas; proof report required | User selects critical-path mode |
| `incremental` | Files/claims invalidated by fingerprint drift + dependent claims | No full unified rewrite; update affected claims, traces, reports | After source changes / resume |

**Critical-path procedure (APPROVED):** (1) Heuristics propose candidate entry points, workflows, and files from inventory/discover signals. (2) Present the candidate set to the user. (3) Analyze only after the user confirms or edits the set. Never finalize critical-path scope silently.

**Backward compatibility:** Invoking Deep Reconcile / DPI without mode or supervised flags behaves as today’s `full` path (Phases 0–11, existing gates). Supervised per-task approval is **opt-in** only.

### 3.2 Command surface

| Command / entry | Classification | Behavior |
| --- | --- | --- |
| `/project-intelligence` | EXISTING | Unchanged; writes `docs/project-context/` only |
| `/deep-project-intelligence` | EXTENDED | Default = compatible full run; optional mode + supervised flags documented in skill |
| `Deep Reconcile Docs` workflow | EXTENDED | Surfaces mode + supervised options |
| Benchmark run | NEW | Separate explicit workflow; disabled until corpus + target paths configured |

---

## 4. State storage structure

**Root (NEW):** `<target-repo>/docs/deep-analysis/state/`

Only created when a deep/v2 run writes state. Never written into application source trees outside `docs/`.

**Kit ships (templates/docs only — never pre-populated runtime data):**  
`skills/global/deep-project-intelligence/state-templates/` (README + schema documentation + empty JSON shape examples).

**Runtime (created by `project_state.py init` inside the target repo only when a deep/v2 run starts):**

```text
docs/deep-analysis/state/
  README.md                      # copied/adapted from kit template at init
  run.json                       # active run metadata, mode, toolkit version, lock status
  id_sequences.json              # monotonic ID counters (single allocator)
  fingerprints.json              # source fingerprint registry (files)
  claims.json                    # knowledge registry (canonical)
  evidence.json                  # evidence registry (canonical)
  claim_deps.json                # claim → evidence/source dependency index (canonical)
  aliases.json                   # copy of label migration map used by projections
  investigations.json            # (I3+) investigation queue
  approvals.json                 # (I3+) approval decisions
  executions.json                # (I3+) agent/role execution log
  verifications.json             # (I2+) verification decisions
  coverage_snapshots.json        # (I2+/I8) coverage/confidence/completeness snapshots
  .write.lock                    # exclusive run lock (not a registry)
  benchmark/                     # (I5+) isolated benchmark workspace under DPI design
    config.json
    requirements.json
    discovery_claims.json
    reconciliation.json
    ALLOWLIST.txt
    FORBIDDEN.txt
```

**Formats:** JSON for machine state (stdlib `json` only). No new dependencies. Prefer JSON over YAML for all state files.

**Atomicity:** All state writes use write-temp-then-replace (same pattern as `inventory.py` `write_atomic`).

**Projection:** `project_state.py project` regenerates Markdown views from JSON. If Markdown and JSON disagree, JSON wins; re-project to repair views.

**Projection safety (I1 locked):**

- Always write `docs/deep-analysis/knowledge-claims.md` with `<!-- deep-analysis:projected-from-state -->`.
- Overwrite `evidence-registry.md` only if absent or already marked `projected-from-state`.
- Preserve unmarked legacy `evidence-registry.md`; warn and write `evidence-registry.projected.md` instead.
- Never overwrite `<!-- deep-analysis:manual -->` files or `knowledge-catalog.md`.

**Locking:** Acquire `state/.write.lock` via atomic exclusive create (`O_CREAT|O_EXCL`). Stale locks (dead PID or TTL 6h) require `unlock --force`; never check-then-create.

**Relationship to `.checkpoint.json`:** Checkpoint remains the file-analysis resume authority (EXISTING). `run.json` records `checkpoint_ref` and `mode`. Fingerprints in state are derived from checkpoint hashes; do not fork a second hash algorithm.

---

## 5. Data contracts and schemas

### 5.1 Common types

```json
{
  "schema_version": "pi-v2.0",
  "updated_at": "2026-12-08T00:00:00Z"
}
```

IDs are stable **monotonic human-readable** strings: `CLM-0001`, `EVD-0001`, `INV-0001`, `APR-0001`, `EXE-0001`, `VER-0001`, `REQ-0001`, `SNP-0001`.

**Allocation (APPROVED):** `id_sequences.json` is the sole allocator. Locked schema:

```json
{
  "schema_version": "pi-v2.0",
  "updated_at": "2026-12-08T00:00:00Z",
  "sequences": {
    "CLM": 0,
    "EVD": 0,
    "INV": 0,
    "APR": 0,
    "EXE": 0,
    "VER": 0,
    "REQ": 0,
    "SNP": 0
  }
}
```

`allocate_id(kind)` under the write lock reads `sequences[kind]`, increments, atomic-writes the file, returns `{KIND}-{n:04d}`. Resumed/interrupted runs continue from persisted counters — never restart at 1 if sequences exist. Collision check: refuse allocate if ID already present in the corresponding store.

Paths in state are repo-relative POSIX (`as_posix()`), matching inventory.

### 5.2 Knowledge claim schema (`claims.json`) — NEW store, EXTENDED concept

```json
{
  "schema_version": "pi-v2.0",
  "claims": [
    {
      "id": "CLM-0001",
      "title": "Sales invoice save posts stock",
      "description": "When Save succeeds, stock quantities are decremented via procedure X.",
      "category": "Business Rule",
      "module": "Sales",
      "source_type": "implementation",
      "evidence_ids": ["EVD-0010", "EVD-0011"],
      "confidence": "medium",
      "verification_status": "partially_verified",
      "freshness": "fresh",
      "source_fingerprint": "sha256:…",
      "dependencies": ["CLM-0002"],
      "last_verified_at": "2026-12-08T01:00:00Z",
      "notes": "",
      "legacy_labels": {
        "evidence_tag": "VERIFIED",
        "claim_status_v1": "Traced"
      },
      "origin": {
        "run_id": "RUN-…",
        "role": "business_rules",
        "benchmark_req_id": null
      }
    }
  ]
}
```

**Categories (closed set, extensible later):**  
Architecture, Module, Component, UI Action, Execution Flow, API, Controller, Service, Business Rule, Database, Stored Procedure, Data Mutation, Integration, Background Job, Security, Configuration, Failure Scenario, Recovery, Performance, Operational Behavior.

**`source_type`:** `implementation` | `documentation` | `inference` | `runtime` | `human`.

**`confidence`:** `high` | `medium` | `low`.

**`verification_status` (v2 canonical):**  
`verified` | `partially_verified` | `unverified` | `rejected` | `conflicted` | `stale`.

**`freshness`:** `fresh` | `possibly_stale` | `stale`.

**Alias mapping (EXISTING labels preserved in reports):**

| Existing | Maps to / stored as |
| --- | --- |
| `[VERIFIED]` | evidence tag; claim may be `verified` only after Verification role |
| `[INFERRED]` | `source_type=inference`; confidence ≤ medium |
| `[UNKNOWN]` / `[NEEDS INVESTIGATION]` | no verified claim; investigation task |
| §10 `Discovered`…`Verified` | `legacy_labels.claim_status_v1`; drive workflow, not replace v2 status |
| Doc verdicts `Implemented`, `Outdated`, … | reconciliation aliases (§10) |

Investigating roles may set provisional claim fields. Only the Verification role may set `verification_status` to `verified` or `rejected` (or orchestrator applying a recorded VER decision).

### 5.3 Evidence schema (`evidence.json`) — EXTENDED (I2 lifecycle fields)

```json
{
  "schema_version": "pi-v2.0",
  "evidence": [
    {
      "id": "EVD-0010",
      "kind": "source_excerpt",
      "path": "src/Sales/InvoiceService.cs",
      "symbol": "InvoiceService.Save",
      "line_start": 120,
      "line_end": 148,
      "content_fingerprint": "sha256:…",
      "path_fingerprint": "sha256:…",
      "observed": "Calls sp_PostStock with invoice lines.",
      "supports_claim_ids": ["CLM-0001"],
      "layer": "backend",
      "provenance": "investigation",
      "validity": "valid",
      "collected_by": "EXE-…",
      "collected_at": "2026-12-08T00:30:00Z",
      "last_integrity_check_at": "2026-12-08T02:00:00Z",
      "last_verified_at": null,
      "notes": ""
    }
  ]
}
```

**`kind`:** `source_excerpt` | `config` | `test` | `trace_segment` | `doc_section` | `git_history` | `absence_search` | `sql_object` | `job_registration` | `integration_call`.

**`layer` (optional, for future operation tracing):** `frontend` | `backend` | `database` | `job` | `integration` | `config` | `test` | `unknown`.

**`provenance`:** `investigation` | `verification` | `import` | `human` | `sync`.

**`validity`:** `valid` | `path_missing` | `content_changed` | `symbol_unresolved` | `integrity_failed` | `superseded`.

- `content_fingerprint`: hash of referenced file bytes (or excerpt bytes when line range present and extractable).
- `path_fingerprint`: hash of the normalized repo-relative path string (stable identity aid).
- Line numbers must not be fabricated; if unknown, omit and rely on symbol + fingerprint.
- I1 evidence rows without I2 fields remain valid; readers treat missing `validity` as `valid` and missing timestamps as null until `check-freshness` / migration fills them.

### 5.4 Source fingerprint + dependency schemas — EXTENDED / NEW

`fingerprints.json` (EXTENDED from checkpoint hashes):

```json
{
  "schema_version": "pi-v2.0",
  "repo_fingerprint": "sha256:…",
  "files": {
    "src/Sales/InvoiceService.cs": {
      "sha256": "…",
      "seen_sha256": "…",
      "status": "Fully Analyzed"
    }
  }
}
```

`claim_deps.json` (NEW):

```json
{
  "schema_version": "pi-v2.0",
  "deps": [
    {
      "claim_id": "CLM-0001",
      "evidence_ids": ["EVD-0010"],
      "paths": ["src/Sales/InvoiceService.cs", "db/procs/sp_PostStock.sql"],
      "symbols": ["InvoiceService.Save", "sp_PostStock"]
    }
  ]
}
```

**Freshness vs invalidity (I2 locked):**

| Event | Evidence | Claim `freshness` | Claim `verification_status` |
| --- | --- | --- | --- |
| Dependent path content changed | `validity=content_changed` | `possibly_stale` (or `stale` if previously verified) | If was `verified` / `partially_verified` → set to `stale` (**not** `rejected`) |
| Dependent path deleted/missing | `validity=path_missing` | `stale` | If was verified/partial → `stale` |
| Path moved (old missing, new unknown) | `path_missing` on old path | `possibly_stale` | unchanged unless was verified → `stale` |
| Unrelated paths change | unchanged | unchanged | unchanged |
| Verifier rejects claim on semantic grounds | may stay `valid` | unchanged or per verifier | `rejected` (requires VER record) |

Source change alone never proves the claim false. `rejected` / `conflicted` require an independent verification decision. Investigation enqueue remains I3.

### 5.5 Investigation + approval + execution — NEW

`investigations.json`:

```json
{
  "schema_version": "pi-v2.0",
  "tasks": [
    {
      "id": "INV-0042",
      "objective": "Trace Save invoice stock side effects to procedures and tables",
      "reason": "Execution trace incomplete after service layer",
      "related_claim_ids": ["CLM-0001"],
      "missing_evidence": ["DB write targets", "transaction boundary"],
      "relevant_paths": ["src/Sales/InvoiceService.cs"],
      "relevant_symbols": ["InvoiceService.Save"],
      "expected_deliverables": ["updated trace", "claims", "evidence rows"],
      "priority": "high",
      "risk": "high",
      "required_role": "database",
      "estimated_scope": "medium",
      "approval_status": "pending",
      "approval_id": null,
      "execution_id": null,
      "verification_id": null,
      "created_at": "…",
      "updated_at": "…"
    }
  ]
}
```

`approval_status`:** `pending` | `approved` | `rejected` | `deferred` | `expired`.

`approvals.json`:

```json
{
  "schema_version": "pi-v2.0",
  "decisions": [
    {
      "id": "APR-0007",
      "investigation_id": "INV-0042",
      "decision": "approved",
      "scope_paths_allowlist": ["src/Sales/", "db/procs/"],
      "forbidden_paths": ["docs/deep-analysis/state/benchmark/requirements.json"],
      "destructive_allowed": false,
      "external_systems_allowed": false,
      "decided_by": "user",
      "decided_at": "…",
      "notes": ""
    }
  ]
}
```

`executions.json`:

```json
{
  "schema_version": "pi-v2.0",
  "executions": [
    {
      "id": "EXE-0015",
      "investigation_id": "INV-0042",
      "approval_id": "APR-0007",
      "role": "database",
      "started_at": "…",
      "ended_at": "…",
      "status": "completed",
      "outputs": {
        "claim_ids": ["CLM-0001"],
        "evidence_ids": ["EVD-0010"],
        "markdown_touched": ["docs/deep-analysis/execution-traces.md"]
      },
      "notes": ""
    }
  ]
}
```

### 5.6 Verification schema (`verifications.json`) — NEW (I2)

Created by I2 `init` / `migrate-i2`. I1 reserved `VER` sequence kind but did not create this file.

```json
{
  "schema_version": "pi-v2.0",
  "updated_at": "2026-12-08T02:00:00Z",
  "decisions": [
    {
      "id": "VER-0003",
      "claim_id": "CLM-0001",
      "investigation_id": null,
      "execution_id": null,
      "result": "partially_verified",
      "checks": {
        "sources_exist": true,
        "sources_support_claim": true,
        "execution_path_complete": false,
        "missing_branches": true,
        "contradictions_found": false,
        "inference_only": false,
        "evidence_fresh": true,
        "source_version_match": "unknown"
      },
      "reinspected_paths": ["src/Sales/InvoiceService.cs"],
      "allowlist_paths": ["src/Sales/InvoiceService.cs"],
      "forbidden_paths_respected": true,
      "rationale": "Service call verified; procedure body not opened.",
      "verifier_run_id": "RUN-VERIFY-…",
      "decided_at": "…"
    }
  ]
}
```

**`result` (VER decision):** `verified` | `partially_verified` | `unverified` | `rejected` | `conflicted`.  
Do **not** use `stale` as a VER result — claim `verification_status=stale` is set only by freshness detection when prior verification is no longer trusted.

- `investigation_id` / `execution_id` may be null until I3.
- `reinspected_paths` must be non-empty for `verified` / `partially_verified` / `rejected` / `conflicted`.
- `forbidden_paths_respected` must be true for accepted records.
- Only `record-verification` (applying a VER decision) may set claim `verified` / `partially_verified` / `rejected` / `conflicted`. Freshness never auto-promotes to `verified`.

Verifier must not trust investigator prose; it re-opens allowlisted sources listed on the claim’s evidence.

### 5.7 Coverage snapshot schema — NEW / EXTENDED metrics

```json
{
  "schema_version": "pi-v2.0",
  "snapshots": [
    {
      "id": "SNP-0001",
      "run_id": "RUN-…",
      "mode": "critical_path",
      "captured_at": "…",
      "coverage": {
        "requirements_discovered": {"n": 40, "d": 50},
        "dimensions": {
          "file": {"discovered": 100, "analyzed": 80, "d": 100},
          "runtime_flow": {"traced": 5, "d": 12}
        }
      },
      "confidence": {
        "verified_claims": 10,
        "partially_verified_claims": 8,
        "unverified_claims": 20,
        "mean_confidence_weight": 0.62
      },
      "completeness": {
        "critical_workflows_fully_traced": {"n": 3, "d": 7},
        "critical_workflows_with_failure_paths": {"n": 1, "d": 7},
        "business_rules_with_db_impact": {"n": 2, "d": 7}
      },
      "queue": {
        "pending_approvals": 2,
        "completed_investigations": 5,
        "critical_uninvestigated": 4
      }
    }
  ]
}
```

**Never** publish one overall “understanding %” that merges these three.

---

## 6. Component interfaces

| Producer | Contract | Consumer |
| --- | --- | --- |
| `inventory.py` | `.checkpoint.json` file hashes/statuses | Orchestrator; fingerprint sync into `fingerprints.json` |
| `discover.py` | `docs/project-context/` + `.discovery.json` | Humans; optional claim seeds for project cards only |
| Orchestrator | Creates/updates `run.json`, queue, approvals linkage | Roles, verifier, reporters |
| Role execution | Appends claims/evidence/deps; may update Markdown analysis files | Verifier; projections |
| Verifier | Appends `verifications.json`; updates claim verification fields | Coverage snapshots; final-audit |
| Benchmark ingest | Writes `benchmark/requirements.json` only | Reconciliation (after discovery sealed) |
| Blind discovery | Writes `benchmark/discovery_claims.json` only; allowlist excludes requirements | Reconciliation |
| Reconciliation | Writes `benchmark/reconciliation.json` + optional claim imports marked `source_type` | Reports |
| `project_state.py` | Init/validate/allocate/project | Orchestrator, roles, tests, Markdown views |
| Label alias map (`aliases.json` + kit canonical) | Bidirectional map old ↔ v2 | All reporters / projectors |

**Write ACL (logical):**

| Path class | Orchestrator | Role | Verifier | Benchmark ingest | Blind discovery |
| --- | --- | --- | --- | --- | --- |
| Target app source | no | no | no | no | no |
| `docs/deep-analysis/*.md` (non-state) | yes | yes (scoped) | yes (audit notes) | no | no |
| `docs/deep-analysis/state/*` (non-benchmark) | yes | claims/evidence/deps/exec | verifications + claim status | no | no |
| `state/benchmark/requirements.json` | no | no | no | yes | **no** |
| `state/benchmark/discovery_claims.json` | no | no | no | no | yes |
| `docs/unified/` | yes (mode gates) | limited | no | no | no |
| `docs/project-context/` | link/update only per existing rules | no (unless PI run) | no | no | no |

---

## 7. Investigation lifecycle

```text
detect gap → create INV (approval_status=pending)
    → present task + allowlist to user
    → wait for APR
    → if rejected/deferred: stop
    → if approved: EXE with required_role
    → role collects evidence + provisional claims
    → spawn Verifier (fresh context, allowlist)
    → VER accept | partially_verified | reject | request more (new INV)
    → update claims, projections, coverage snapshot
```

**Gap sources (EXTENDED):** incomplete traces, unverified/stale claims, conflicts, missing DB impact on critical flows, failed scenario items, inventory `Requires Further Investigation`, Phase 10 blockers in full mode.

**Priority inputs:** business criticality, risk, dependency fan-out, evidence weakness — not undocumented file count alone.

---

## 8. Approval lifecycle

1. Orchestrator never expands allowlist beyond APR without a new approval.
2. `destructive_allowed` and `external_systems_allowed` default `false`.
3. Live DB / network / migrations require separate APR fields set true by user.
4. Expiry: optional `expires_at` on APR; expired → re-approval.
5. Opt-in: supervised mode requires APR per INV. Compatible full mode may batch-approve “continue phase batch N” for existing UX, still recording APR rows when supervised flag is on.

---

## 9. Independent verification isolation

### Requirements (APPROVED)

- Fresh **isolated Task/Subagent** execution context with a frozen brief (no investigator transcript, no shared investigation thread).
- Strict source path allowlists from APR + claim evidence paths.
- Read-only to application source.
- Explicit prevention of benchmark knowledge leakage (no access to expected answers, requirements.json, or reconciliation keys).
- Verifier independently re-opens allowlisted sources; does not accept investigator conclusions.

### Verifier brief contract (NEW)

Inputs allowed:

- Claim ID + claim text (not investigator reasoning dump).
- Evidence IDs with paths/symbols/line ranges.
- Allowlist paths.
- FORBIDDEN list (always includes `state/benchmark/requirements.json`, `reconciliation.json`, and any expected-answer fixtures).

Inputs forbidden:

- Investigator chat history / parent transcript.
- Benchmark requirements / expected classifications.
- Unrestricted shared investigation context.
- Prior verifier-desired outcome.

Outputs: one VER decision object; optional Markdown note in `final-audit.md`.

### Isolation limitations (must remain documented)

Cursor Task/subagent isolation is **best-effort process isolation**, not a hardware security boundary:

- The verifier might still see the same machine filesystem if allowlists are misconfigured — enforce path checks in briefs **and** in `project_state.py` helpers that load benchmark files.
- Model weights / vendor logging are outside kit control.
- A user who pastes investigator conclusions into the verifier brief defeats isolation — orchestrator must not do that.
- Residual risk: same-user session memory in the product UI. Mitigate with fresh Task, minimal brief, FORBIDDEN paths, and honest documentation in skill/reference.

---

## 9.1 Access boundaries (canonical)

| Stage | May read | May write | Must not access |
| --- | --- | --- | --- |
| Benchmark **ingestion** | External corpus (configured path), optional baseline metadata | `state/benchmark/requirements.json`, ingest notes | Target app mutation; discovery_claims; verifier decisions |
| **Blind discovery** | Target source (read-only), inventory/checkpoint, adapters | `state/benchmark/discovery_claims.json` only | `requirements.json`, reconciliation expected answers, `docs/unified/` if seeded from corpus, investigator claims derived from corpus |
| **Reconciliation** | Sealed requirements + sealed discovery_claims + target evidence as needed | `state/benchmark/reconciliation.json`; optional import to claims with `source_type=documentation` flagged | Mutating discovery mid-reconcile; silent overwrite of verified claims |
| **Verification** | Claim text, evidence paths on allowlist, target source excerpts | `verifications.json`; claim verification fields | Benchmark expected answers; investigator rationale dumps; paths outside allowlist |

Corpus directories are **external and configurable**; they are never required to live inside the target application repo. Engine code lives under `skills/global/deep-project-intelligence/benchmark/` (I5).

---

## 10. Legacy benchmark ingestion and blind discovery

### Configuration (`benchmark/config.json`) — NEW (I5)

```json
{
  "schema_version": "pi-v2.0",
  "documentation_root": "/absolute/or/repo-relative/path/to/corpus",
  "documentation_label": "Amany",
  "target_repo": "/absolute/path/to/application/repo",
  "baseline": {
    "label": "configurable-baseline",
    "git_commit": null,
    "git_branch": null,
    "notes": "Record original doc provenance without hardcoding OS-specific paths"
  },
  "isolation": {
    "blind_discovery": true,
    "requirements_path": "docs/deep-analysis/state/benchmark/requirements.json"
  }
}
```

Paths are configurable across macOS/Linux/Windows. No hardcoded `D:\PLUGIN-NEW` or Amany paths in kit code.

**Gate:** Benchmark validation against Amany does not start until the user supplies corpus + target (+ optional baseline). Until then, tests use `tests/fixtures/` synthetic docs only.

### Pipeline

1. **Ingest (benchmark side):** Read all legacy docs → extract atomic requirements → `requirements.json` (`REQ-…` with doc path + section).
2. **Seal requirements:** Mark ingest complete; discovery role must not read this file.
3. **Blind discovery:** Fresh context; allowlist = target source (+ inventory outputs if needed); write `discovery_claims.json` only.
4. **Source version alignment:** Compare baseline git identity / fingerprints; record `SOURCE_VERSION_DRIFT` candidates without auto-blaming docs.
5. **Reconcile:** Only after discovery sealed → produce `reconciliation.json`.

### Reconciliation classifications (v2) with aliases

| v2 class | Alias from existing DPI verdicts |
| --- | --- |
| `DISCOVERED_AND_VERIFIED` | `Implemented` + verified evidence |
| `PARTIALLY_DISCOVERED` | `Partially Implemented` |
| `MISSING` | `Missing From Code` (after search recorded) |
| `CONFLICTING` | `Incorrect` / conflicts register |
| `NOT_VERIFIABLE_FROM_REPOSITORY` | `Impossible To Verify` |
| `SOURCE_VERSION_DRIFT` | `Different Code Version` |

Existing reports continue to show old labels; new benchmark reports may show v2 classes with alias footnotes.

---

## 11. Incremental invalidation

1. On inventory re-run, sync `fingerprints.json` from `.checkpoint.json`.
2. For each changed path, find `claim_deps` rows.
3. Mark linked evidence/claims `possibly_stale` / `stale`.
4. Create INVs with `required_role` inferred from claim category.
5. In `incremental` mode, do not reset unrelated `Fully Analyzed` files.
6. Preserve unaffected claims.

---

## 12. Scenario-based comprehension

**EXISTING:** Doc Q&A comprehension self-test (keep).

**NEW:** `docs/deep-analysis/scenario-comprehension.md` + optional `state/scenarios.json`.

Scenario sources: benchmark requirements, critical traced workflows, high-risk DB mutations.

Each scenario asks for end-to-end flow (UI→API→services→DB→jobs→effects→failures) with evidence citations.

**Scoring dimensions (separate scores, not one %):**

- Factual correctness vs source
- Evidence quality
- Execution completeness
- Explicit unknowns / non-fabrication

Never claim 100% project understanding from scenario scores.

---

## 13. Coverage, Confidence, Completeness

| Metric | Definition | Primary inputs |
| --- | --- | --- |
| **Coverage** | Share of known requirements / inventory dimensions discovered or analyzed | requirements set or §11 denominators |
| **Confidence** | Strength of independent verification on accepted claims | `verifications.json`, confidence field |
| **Completeness** | Depth on important workflows (trace + rules + DB + failure) | critical workflow set, traces, claims |

Existing multi-dimension table in `coverage-report.md` remains; snapshots add the three product metrics without collapsing them.

---

## 14. Orchestrator and role skills

### Orchestrator — NEW responsibility on EXTENDED DPI / workflow

Owns mode selection, queue, approvals, dispatch, projection triggers, snapshot writes. Does not deeply analyze every file itself when roles are used.

### Roles — NEW briefs / skill sections (not nine permanent agents)

| Role id | Reuses |
| --- | --- |
| `architecture` | DPI Phases 1–2, adapters |
| `frontend` | DPI frontend analysis, `codebase-intelligence` |
| `backend` | DPI backend/runtime, `codebase-intelligence` |
| `business_rules` | DPI §14, `business-logic-auditor` |
| `database` | DPI database-analysis |
| `integration` | DPI integrations |
| `jobs` | jobs-catalog / backend jobs sections |
| `failure` | failure/recovery sections of traces |
| `verification` | Phase 11 auditor, strengthened isolation |

Packaging (APPROVED): `skills/global/deep-project-intelligence/roles/*.md` only. Do **not** add PI investigator entries under kit `agents/` unless a future requirement justifies it. I1 shipped `roles/README.md`. **I2 ships `roles/verification.md` only.** Remaining investigation role briefs arrive in I3+.

---

## 15. Backward compatibility and migration

1. `/project-intelligence` behavior unchanged.
2. DPI without v2 flags = today’s `full` run (compatible); supervised remains opt-in.
3. Existing Markdown registries remain valid; structured state is additive.
4. `.checkpoint.json` schema unchanged; state reads it.
5. Label aliases: projections emit both old tags and v2 fields; readers of old docs ignore state.
6. Migration (I1+): optional one-way import of `knowledge-catalog.md` rows → claims with `verification_status=unverified` (does not delete the catalog).
7. Manual markers (`<!-- deep-analysis:manual -->`, `<!-- project-intelligence:manual -->`) honored.
8. No deletion of existing deliverable filenames.
9. **Target application source remains read-only** for all PI/DPI/v2 operations.
10. When state exists, metrics and claim identity are taken from JSON; Markdown is regenerated by `project_state.py project`, not hand-edited as authority.

### Phase 0 audit alignment

| Audit finding | Design resolution |
| --- | --- |
| Evolve, don’t rebuild | Confirmed |
| Machine state under `docs/deep-analysis/state/` | Confirmed |
| Supervised autonomy missing | Opt-in supervised (I3); default compatible |
| Knowledge registry partial | I1 canonical `claims.json` + projector |
| No leakage / benchmark engine | §9.1 + DPI `benchmark/` (I5); Amany gated |
| Claim-level invalidation missing | Deps in I1; invalidation loop I7 |
| Coverage/confidence/completeness | Schema in design; snapshots I2+/I8 |
| Same-session auditor risk | Fresh Task/subagent + documented limits |

---

## 16. Operational resilience

### State corruption

- On load, validate `schema_version` and required keys.
- If JSON is truncated/invalid: do **not** write over it blindly. Copy to `*.corrupt.<UTC-timestamp>.json`, set `run.json` status to `corrupt`, exit non-zero with message requiring `project_state.py repair` (rebuild empty store for that file after backup) or manual restore.
- Projections never run against unvalidated state.

### Interrupted runs

- `run.json.status`: `idle` | `running` | `interrupted` | `corrupt`.
- Start: acquire `.write.lock`, set `running`.
- Clean finish: set `idle`, release lock.
- If lock exists with dead/stale owner (PID dead or lock older than configured TTL, default 6h): mark `interrupted`, refuse new writers until `project_state.py unlock --force` (explicit) or resume command clears it.
- All mutations use atomic replace so a crash leaves either old or new file, not half-written JSON.

### Concurrent execution

- Only one writer per target repo state directory.
- Acquire lock with exclusive file creation (`O_CREAT|O_EXCL`), not check-then-create.
- Second `init`/`mutate` while lock held fails fast with a clear error (no silent merge).
- `project` is a writer and must hold the lock.
- Readers may read without lock for display **only** when `status=idle`; if `running`, any unlocked read is `provisional`.

### ID allocation across resume

- Counters live only in `id_sequences.json` under nested `sequences`.
- Allocate under lock: read → bump → atomic write sequences → return ID → insert into store in same locked critical section when possible.
- Never reuse IDs. Never renumber existing claims on resume.

---

## 17. Testing strategy

| Layer | What | Notes |
| --- | --- | --- |
| EXISTING | `test_discover`, `test_deep_inventory`, universal/team-grade contracts | Must stay green |
| I1 NEW | `project_state` init/validate/allocate/project/lock/corrupt | Stdlib unittest + temp repos |
| I1 NEW | Alias map completeness for evidence tags | Old labels ↔ v2 |
| I2+ | Approval gate, verification, stale | Later increments |
| I5+ | Isolation path guards, synthetic benchmark | Later; Amany deferred |
| OUT OF SCOPE | Claiming agent quality without scenarios | Proof reports remain required |

---

## 18. Implementation increments and dependencies

| Increment | Scope | Depends on | Touches (expected) |
| --- | --- | --- | --- |
| **I1 Knowledge foundation** | `project_state.py`; kit `state-templates/`; claims/evidence/deps/fingerprints/run/id_sequences/aliases; Markdown projection; reference notes; `roles/README.md` stub; tests | Gate B + I1 plan approval | DPI skill tree + tests; **no** discover/inventory behavior change; **no** target app source |
| **I2 Verification + freshness** | Evidence lifecycle fields; `verifications.json`; deterministic freshness check; record-verification; `roles/verification.md`; isolation pack; no auto-verify | I1 closed + I2 plan approval | `project_state.py`, state-templates, reference, `roles/verification.md`, tests |
| **I3 Supervised queue** | investigations/approvals/executions, orchestrator text, opt-in supervised, role briefs | I1–I2 + plan | SKILL/workflow/`roles/*`, tests |
| **I4 Gap engine** | INV generation | I3 + plan | reference + optional helper |
| **I5 Benchmark engine** | DPI `benchmark/` ingest/blind/reconcile + fixtures | I1–I2 + plan; Amany paths user-supplied | `benchmark/*`, fixtures |
| **I6 Scenarios** | scenario harness + scoring | I1–I2 + plan | reference + tests |
| **I7 Incremental mode** | mode wiring + claim invalidation loop | I1, I3–I4 + plan | SKILL/workflow, tests |
| **I8 Final validation** | regression + guides/CHANGELOG | prior + plan | docs as needed |

**Frozen in I1:** `discover.py`, `inventory.py` behavior. Prefer reading `.checkpoint.json` over modifying inventory.

---

## 19. Risks and trade-offs

| Risk | Trade-off / mitigation |
| --- | --- |
| Agents ignore state and write only Markdown | `project_state.py` is authority; proof reports cite claim IDs from JSON |
| Supervised mode slows deep runs | Opt-in; default remains compatible full run |
| Critical-path under-declares scope | Heuristic candidates + mandatory user confirmation + out-of-scope list |
| Task/subagent isolation limits | Documented in §9; FORBIDDEN paths; minimal briefs |
| State/Markdown drift | JSON wins; re-project |
| Concurrent runs | Exclusive `.write.lock` |
| Corrupt JSON | Quarantine + explicit repair |
| SKILL.md 500-line limit | Detail in reference / state-templates / roles |

---

## 20. Gate B decisions (APPROVED — locked)

1. **Supervised mode:** Opt-in; preserve current default behavior.
2. **Critical path:** Heuristic candidates → explicit user confirmation before scope finalization.
3. **Markdown projection:** Stdlib `project_state.py`; JSON is sole source of truth; Markdown is deterministic projection.
4. **Roles:** `roles/*.md` under DPI; no separate PI agents directory unless future need.
5. **Verifier isolation:** Fresh Task/subagent + allowlists + no benchmark answers / investigator conclusions; document isolation limits.
6. **Claim IDs:** Monotonic `CLM-0001` style via `id_sequences.json` with lock-safe allocation.
7. **State templates:** Ship README/schema docs in kit; create runtime state only on run init; no misleading pre-populated state.
8. **Benchmark location:** Engine under DPI `benchmark/`; corpora external/configurable.

---

## 21. Design acceptance

Gate B is **APPROVED** with §20 locked. Implementation requires a separate approved plan per increment. Next: I1 plan only — no I2–I8 code until those plans are approved.
