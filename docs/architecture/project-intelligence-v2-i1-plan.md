# Project Intelligence v2 — I1 Knowledge Foundation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task after **explicit I1 plan approval**. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add the canonical deep-analysis knowledge state layer (`project_state.py`, kit templates, claims/evidence/deps/fingerprints/run/id sequences/aliases, deterministic Markdown projection, and tests) without changing default PI/DPI behavior or any target application source.

**Architecture:** Evolve DPI in place. Runtime JSON under `<target>/docs/deep-analysis/state/` is the sole source of truth per concern; `project_state.py` initializes, validates, lock-protects, allocates monotonic IDs, and projects Markdown. Kit ships documentation templates only. `discover.py` / `inventory.py` stay behaviorally frozen.

**Tech Stack:** Python 3 standard library only (`json`, `pathlib`, `tempfile`, `os`, `unittest`). No new packages.

**Design refs:** [`project-intelligence-v2-design.md`](project-intelligence-v2-design.md) (Gate B APPROVED), [`project-intelligence-v2-audit.md`](project-intelligence-v2-audit.md) (Phase 0 APPROVED).

**Plan status:** Amended after review (**APPROVAL RECOMMENDED WITH CHANGES** incorporated). Awaiting explicit approval of this amended plan before any code.

**Out of scope for I1:** I2–I8; `import-catalog`; modifying `scripts/kit.py` unless a demonstrated install/validate failure requires it; full role briefs; benchmark engine; supervised queue; verification workflow.

---

## Global Constraints

- Target application source: **read-only** (never modify).
- Writes only under `<repo>/docs/deep-analysis/` (state + allowed projections) and listed kit source files.
- No new npm/NuGet/pip dependencies.
- Preserve `/project-intelligence` and default DPI full-run behavior.
- Exactly one canonical JSON store per I1 concern.
- Markdown is projection, never authority.
- Resolve symlinks before path validation; refuse `.git` and application-source writes.
- Extend existing tests by **adding** assertions only; never weaken existing assertions.
- Keep `discover.py` and `inventory.py` frozen.
- Do **not** modify `scripts/kit.py` unless validate/install demonstrably fails without it.
- Defer `import-catalog` entirely from I1.
- `kit:mamdouh-engineering-kit` marker on skill docs.
- Run `./scripts/validate-kit.sh` before claiming I1 complete.
- Do **not** commit unless the user explicitly asks.

---

## Mandatory constraints (review amendments)

### 1. Projection safety

| Target file | Rule |
| --- | --- |
| `docs/deep-analysis/knowledge-claims.md` | **Always** generate/overwrite when `project` succeeds (new projection). Must include `<!-- deep-analysis:projected-from-state -->`. |
| `docs/deep-analysis/evidence-registry.md` | Overwrite **only if** absent **or** file already contains `<!-- deep-analysis:projected-from-state -->`. |
| Existing **unmarked** `evidence-registry.md` | **Preserve** bytes unchanged. Emit warning on stderr. Optionally write `evidence-registry.projected.md` with the projection instead. |
| `<!-- deep-analysis:manual -->` on any projection target | **Never** overwrite. |
| `docs/deep-analysis/knowledge-catalog.md` | **Never** overwrite, delete, or replace. |

### 2. Locked `id_sequences.json` schema

Exact shape (all implementations and tests must use this):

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

- After allocating `CLM-0001`, `sequences.CLM` must be `1`.
- ID format: `{KIND}-{n:04d}` with `n` = value after increment (first CLM → `CLM-0001`).
- Never store bare top-level `"CLM": N` without the `sequences` object.
- `schema_version` and `sequences` are required; missing/invalid → schema-invalid (see §4).

### 3. Locking and recovery

**Acquire (exclusive):**

1. Resolve state dir; ensure it exists only after path confinement checks.
2. Create `state/.write.lock` with **atomic exclusive create** (`os.open(..., os.O_CREAT | os.O_EXCL | os.O_WRONLY)` or equivalent). **Not** check-then-create.
3. If create fails because lock exists → read metadata; apply stale rules; otherwise fail with non-zero exit (“lock held”).
4. On success, write lock metadata JSON then continue.

**Lock metadata (UTF-8 JSON inside `.write.lock`):**

```json
{
  "pid": 12345,
  "holder": "project_state",
  "created_at": "2026-12-08T00:00:00Z",
  "hostname": "optional"
}
```

**Stale lock:**

- Consider stale if: (a) `pid` is not alive on this host (best-effort `os.kill(pid, 0)`), **or** (b) `created_at` older than TTL (**default 6 hours**).
- Stale lock → set `run.json.status` to `interrupted` if run.json readable; **do not** auto-delete lock. Refuse writers until `unlock --force` (or successful unlock after verifying stale).
- Non-stale held lock → refuse mutate/allocate/init-reentry/project-that-needs-write with exit ≠ 0.

**`unlock --force`:**

- Allowed only for state under confined path.
- Removes `.write.lock` after writing a stderr warning.
- Sets `run.json.status` to `idle` if run.json valid.
- Does **not** repair corrupt JSON stores.
- Must itself use careful replace; if run.json corrupt, still remove lock but leave run corrupt and warn.

**Concurrent acquisition:** Two processes racing `O_EXCL` → exactly one succeeds; the other fails. Tests must cover contention.

### 4. Corruption and repair

| Condition | Behavior |
| --- | --- |
| Invalid JSON (parse error) | Quarantine to `{name}.corrupt.{UTC-timestamp}.json`; do **not** overwrite original until repair; set `run.status=corrupt` when possible; exit ≠ 0 |
| Schema-invalid (wrong/missing `schema_version`, missing required keys, bad types, invalid enums) | Same quarantine + non-zero exit; never silently “fix” |
| `validate` | Reports all failing stores; quarantines each corrupt file once per run |
| `repair <repo> --store claims` (and peers) | Only after quarantine exists or explicit `--i-know-this-destroys-data`: write **empty valid** store from template; never delete quarantine copies |
| Silent replace | **Forbidden** |

### 5. Path confinement

1. `repo = Path(repo).resolve()` (symlink-resolved).
2. Default state dir = `(repo / "docs" / "deep-analysis" / "state").resolve()`.
3. Every write path must satisfy `inside(resolved_path, repo)` and `inside(resolved_path, deep_analysis_or_state_parent)` as appropriate.
4. Approved write roots: `docs/deep-analysis/state/**` and allowed projection filenames under `docs/deep-analysis/` only.
5. Reject: paths outside repo; `--output` outside `docs/deep-analysis/`; anything under `repo/.git`; writes into application source trees (`src/`, project manifests as targets of write, etc.).
6. Symlink escape tests: state/output that symlink outside approved trees must be rejected.

### 6. Claim validation (pinned before implementation)

**`add-claim` required inputs:** `--title`, `--description`, `--category`, `--module`.

**Defaults for new claims:**

| Field | Default |
| --- | --- |
| `id` | allocated `CLM-####` |
| `source_type` | `implementation` |
| `evidence_ids` | `[]` |
| `confidence` | `low` |
| `verification_status` | `unverified` |
| `freshness` | `fresh` |
| `source_fingerprint` | `""` |
| `dependencies` | `[]` |
| `last_verified_at` | `null` |
| `notes` | `""` |
| `legacy_labels` | `{}` |
| `origin` | `{ "run_id": from run.json or null, "role": null, "benchmark_req_id": null }` |

**Enums — reject invalid values (exit ≠ 0):**

- `category`: `Architecture` \| `Module` \| `Component` \| `UI Action` \| `Execution Flow` \| `API` \| `Controller` \| `Service` \| `Business Rule` \| `Database` \| `Stored Procedure` \| `Data Mutation` \| `Integration` \| `Background Job` \| `Security` \| `Configuration` \| `Failure Scenario` \| `Recovery` \| `Performance` \| `Operational Behavior`
- `source_type`: `implementation` \| `documentation` \| `inference` \| `runtime` \| `human`
- `confidence`: `high` \| `medium` \| `low`
- `verification_status`: `verified` \| `partially_verified` \| `unverified` \| `rejected` \| `conflicted` \| `stale`
- `freshness`: `fresh` \| `possibly_stale` \| `stale`

These enums must appear in `state-templates/schemas.md` **before** Task 2 coding completes (Task 3 may land schemas.md in parallel but validation constants in `project_state.py` must match this plan verbatim).

### 7. Projection acceptance

- AC and tests **must** assert `knowledge-claims.md` exists and contains `projected-from-state` and the new claim id.
- **Forbidden** weak checks like `claims_md.is_file() or out.is_file()`.
- Tests required for: manual marker preserve; unmarked legacy `evidence-registry.md` preserve.

### 8. Scope control

- **`import-catalog`:** deferred to a later increment (not I1).
- **`scripts/kit.py`:** do not modify unless demonstrated failure.
- **Tests:** additive assertions only in `test_universal_understanding.py`.
- **`discover.py` / `inventory.py`:** frozen.

---

## File map (create / modify)

| Path | Action | Notes |
| --- | --- | --- |
| `skills/global/deep-project-intelligence/project_state.py` | Create | Core CLI/library |
| `skills/global/deep-project-intelligence/state-templates/README.md` | Create | Kit template docs |
| `skills/global/deep-project-intelligence/state-templates/schemas.md` | Create | Full I1 schemas + enums + defaults |
| `skills/global/deep-project-intelligence/state-templates/aliases.canonical.json` | Create | Label aliases |
| `skills/global/deep-project-intelligence/state-templates/empty/claims.json` | Create | Empty valid shape |
| `skills/global/deep-project-intelligence/state-templates/empty/evidence.json` | Create | Empty valid shape |
| `skills/global/deep-project-intelligence/state-templates/empty/claim_deps.json` | Create | Empty valid shape |
| `skills/global/deep-project-intelligence/state-templates/empty/fingerprints.json` | Create | Empty valid shape |
| `skills/global/deep-project-intelligence/state-templates/empty/run.json` | Create | Empty valid shape |
| `skills/global/deep-project-intelligence/state-templates/empty/id_sequences.json` | Create | Locked nested `sequences` shape |
| `skills/global/deep-project-intelligence/state-templates/empty/aliases.json` | Create | Empty/copy shape for runtime |
| `skills/global/deep-project-intelligence/roles/README.md` | Create | Stub only |
| `skills/global/deep-project-intelligence/reference.md` | Modify | State + projection + lock docs; optional init |
| `skills/global/deep-project-intelligence/SKILL.md` | Modify | Short optional pointer; ≤500 lines |
| `tests/test_project_state.py` | Create | Full I1 matrix below |
| `tests/test_universal_understanding.py` | Modify | **Add** existence + frozen-scanner assertions only |
| `docs/architecture/project-intelligence-v2-design.md` | Modify (docs only, pre-impl) | Align id_sequences schema + projection/lock notes with this plan |
| `skills/global/deep-project-intelligence/inventory.py` | **Do not modify** | Frozen |
| `skills/global/project-intelligence/discover.py` | **Do not modify** | Frozen |
| `scripts/kit.py` | **Do not modify** (default) | Only if demonstrated install/validate failure |
| Target application source | **Do not modify** | Read-only |

---

## Empty / init JSON shapes (I1)

**`id_sequences.json`:** exact locked schema above with all sequence keys at `0`.

**`claims.json`:**

```json
{
  "schema_version": "pi-v2.0",
  "updated_at": "<UTC>",
  "claims": []
}
```

**`evidence.json`:** `{ "schema_version": "pi-v2.0", "updated_at": "<UTC>", "evidence": [] }`

**`claim_deps.json`:** `{ "schema_version": "pi-v2.0", "updated_at": "<UTC>", "deps": [] }`

**`fingerprints.json`:** `{ "schema_version": "pi-v2.0", "updated_at": "<UTC>", "repo_fingerprint": null, "files": {} }`

**`run.json`:**

```json
{
  "schema_version": "pi-v2.0",
  "updated_at": "<UTC>",
  "run_id": null,
  "mode": "full",
  "status": "idle",
  "toolkit_version": "<from VERSION or unknown>",
  "checkpoint_ref": "docs/deep-analysis/.checkpoint.json",
  "supervised": false
}
```

**`aliases.json`:** copy of canonical aliases map with `schema_version`.

---

## Migration and backward compatibility (I1)

1. Repos without `docs/deep-analysis/state/` behave as today until `project_state.py init`.
2. Existing Markdown registries remain valid; I1 does not delete/rename them.
3. Projection rules in Mandatory §1 — unmarked and manual content preserved; `knowledge-catalog.md` never overwritten.
4. **`import-catalog` deferred** — not in I1 CLI.
5. Default `/deep-project-intelligence` unchanged; state init optional.
6. `/project-intelligence` untouched.

---

## Acceptance criteria (I1) — updated

- **AC-I1-1:** `init <repo>` creates approved state files under `<repo>/docs/deep-analysis/state/` with `schema_version: pi-v2.0` and empty collections; `id_sequences.json` uses nested `sequences`; refuses unsafe output paths.
- **AC-I1-2:** Monotonic IDs via locked schema; after two `allocate CLM`, stdout `CLM-0001` then `CLM-0002` and `sequences.CLM == 2`; resume continues counters; collision with existing claim id refused.
- **AC-I1-3:** Invalid JSON → quarantine `*.corrupt.<timestamp>.json`, exit ≠ 0, original not silently replaced; schema-invalid same behavior.
- **AC-I1-4:** Exclusive lock: held lock blocks writers; concurrent `O_EXCL` contention leaves one winner; stale lock does not auto-clear; `unlock --force` clears lock and sets run `idle` when possible.
- **AC-I1-5:** `project` **always** writes `knowledge-claims.md` with `projected-from-state` and claim ids; never uses weak or-existence checks in tests.
- **AC-I1-5b:** Unmarked existing `evidence-registry.md` preserved byte-identical; warning emitted; optional `evidence-registry.projected.md` may be written.
- **AC-I1-5c:** `evidence-registry.md` with `projected-from-state` may be overwritten by project; with `manual` marker never overwritten; `knowledge-catalog.md` never overwritten.
- **AC-I1-6:** `sync-fingerprints` reads `.checkpoint.json` only; does not modify `inventory.py` or checkpoint file contents’ authority (read-only consume).
- **AC-I1-7:** Kit ships `state-templates/` + `roles/README.md`; no pre-populated runtime analysis state in kit.
- **AC-I1-8:** `discover.py` and `inventory.py` unchanged (git diff quiet on those paths at I1 completion).
- **AC-I1-9:** `validate-kit.sh` exit 0; unittest suite listed in test matrix exit 0.
- **AC-I1-10:** No writes outside `docs/deep-analysis/`; symlink escape rejected; `.git` writes rejected.
- **AC-I1-11:** `add-claim` applies defaults (`unverified`, `evidence_ids=[]`, `dependencies=[]`, …); invalid enum → exit ≠ 0.
- **AC-I1-12:** `repair` restores empty valid store only via explicit repair path; quarantine retained.
- **AC-I1-13:** `test_universal_understanding.py` only **adds** assertions; prior Phase 0–11/adapter/safety asserts remain.

---

## Test matrix (updated)

| Test id | Behavior |
| --- | --- |
| `test_ac_i1_1_init_creates_state` | State files + nested sequences + app source untouched |
| `test_ac_i1_2_monotonic_ids_nested_sequences` | `sequences.CLM` after allocate; resume |
| `test_ac_i1_2_collision_refused` | Pre-seed claim id → allocate that would collide fails or skip unused ids without reuse |
| `test_ac_i1_3_invalid_json_quarantine` | Corrupt claims → quarantine file exists; exit ≠ 0 |
| `test_ac_i1_3_schema_invalid_quarantine` | Valid JSON missing `schema_version` → quarantine/fail |
| `test_ac_i1_4_lock_contention_excl` | Held lock blocks allocate |
| `test_ac_i1_4_stale_lock_requires_force` | Dead pid / old timestamp → still blocked until `unlock --force` |
| `test_ac_i1_4_unlock_force` | Force unlock removes lock; subsequent allocate works |
| `test_ac_i1_4_concurrent_acquire` | Two processes racing init/allocate lock; exactly one critical section success pattern |
| `test_ac_i1_5_knowledge_claims_required` | After add-claim+project, **`knowledge-claims.md` must exist** with marker + `CLM-0001` |
| `test_ac_i1_5b_unmarked_evidence_registry_preserved` | Pre-write unmarked registry content; after project, same bytes; warning path |
| `test_ac_i1_5c_manual_not_overwritten` | Manual marker file preserved |
| `test_ac_i1_5c_projected_evidence_may_update` | File with projected marker may update |
| `test_ac_i1_5c_knowledge_catalog_never_overwritten` | Catalog bytes unchanged after project |
| `test_ac_i1_6_sync_fingerprints` | Checkpoint → fingerprints.json |
| `test_ac_i1_10_output_outside_rejected` | `--output` outside deep-analysis fails |
| `test_ac_i1_10_symlink_escape_rejected` | Symlink state/output escaping approved tree fails |
| `test_ac_i1_11_claim_defaults_and_enum_reject` | Defaults unverified/empty arrays; bad category fails |
| `test_ac_i1_12_repair_keeps_quarantine` | repair writes empty valid; quarantine remains |

Regression (unchanged strength + additive):

```bash
cd /Users/moelshaer/skills
./scripts/validate-kit.sh
python3 -m unittest \
  tests.test_project_state \
  tests.test_deep_inventory \
  tests.test_discover \
  tests.test_universal_understanding \
  tests.test_team_grade_docs \
  tests.test_understanding_reports \
  -v
git diff --quiet HEAD -- \
  skills/global/deep-project-intelligence/inventory.py \
  skills/global/project-intelligence/discover.py
```

Expected: all exit 0.

---

## Task 1: Failing tests for `project_state` core

**Files:**
- Create: `tests/test_project_state.py`

**Interfaces:**
- Produces: failing tests for the full matrix above (implementations absent).

- [ ] **Step 1: Write `tests/test_project_state.py`** implementing every test id in the matrix. Critical excerpts:

```python
# id_sequences assertion after two allocates:
seq = json.loads((state / "id_sequences.json").read_text(encoding="utf-8"))
self.assertEqual(seq["schema_version"], "pi-v2.0")
self.assertEqual(seq["sequences"]["CLM"], 2)

# projection — knowledge-claims.md REQUIRED (no or-check):
claims_md = self.repo / "docs" / "deep-analysis" / "knowledge-claims.md"
self.assertTrue(claims_md.is_file())
text = claims_md.read_text(encoding="utf-8")
self.assertIn("deep-analysis:projected-from-state", text)
self.assertIn("CLM-0001", text)

# unmarked evidence-registry preserved:
reg = self.repo / "docs" / "deep-analysis" / "evidence-registry.md"
original = "# Legacy evidence\nKEEP_ME\n"
reg.parent.mkdir(parents=True, exist_ok=True)
reg.write_text(original, encoding="utf-8")
# init, add-claim, project ...
self.assertEqual(reg.read_text(encoding="utf-8"), original)
```

- [ ] **Step 2: Run tests — expect fail**

```bash
cd /Users/moelshaer/skills && python3 -m unittest tests.test_project_state -v
```

Expected: FAIL (missing `project_state.py` or commands).

---

## Task 2: Implement `project_state.py`

**Files:**
- Create: `skills/global/deep-project-intelligence/project_state.py`

**CLI:** `init | validate | allocate | add-claim | project | sync-fingerprints | unlock | repair`

**Must implement:** confinement + symlink resolve; `O_EXCL` lock; stale detection; `unlock --force`; atomic writes; locked id schema; claim enums/defaults; quarantine; repair; projection safety rules; fingerprint sync read-only from checkpoint.

- [ ] **Step 1: Implement** per mandatory constraints (no `import-catalog`).
- [ ] **Step 2: Run** `python3 -m unittest tests.test_project_state -v` → PASS.
- [ ] **Step 3: Confirm** app `src/` untouched in tests.

---

## Task 3: Kit templates and roles stub

**Files:** as in file map `state-templates/**` and `roles/README.md`.

- [ ] **Step 1–5:** README, **schemas.md with pinned enums/defaults**, aliases.canonical.json, empty JSON including **`empty/id_sequences.json` with nested `sequences`**, `empty/aliases.json`, roles README stub.
- [ ] **Step 6:** Confirm empty templates are documentation only (not live kit analysis state).

---

## Task 4: Wire DPI skill + reference (compatible)

- [ ] **Step 1:** `reference.md` — state layout, projection safety table, lock/corrupt/repair, optional init, enums pointer to schemas.md, defer import-catalog/I2+.
- [ ] **Step 2:** `SKILL.md` — few lines, **optional** state init; never require for compatible full runs; ≤500 lines.
- [ ] **Step 3:** `wc -l` SKILL.md ≤ 500.

---

## Task 5: Contract tests + regression

- [ ] **Step 1:** **Add only** to `test_universal_understanding.py`: `project_state.py`, `state-templates/README.md`, `roles/README.md` exist; keep all existing asserts; keep inventory/discover unchanged check at equal strength.
- [ ] **Step 2:** Run full regression commands in test matrix.
- [ ] **Step 3:** `git diff --quiet` on `inventory.py` and `discover.py` → 0.
- [ ] **Step 4:** Do not commit unless asked.
- [ ] **Step 5:** Do **not** modify `scripts/kit.py` unless Step 2 proves install/validate failure; if so, stop and ask user before editing kit.py.

---

## Task 6: I1 verification report

- [ ] Report AC-I1-1…13 with commands/exit codes; confirm frozen scanners; confirm I2–I8 and import-catalog not started; wait for next increment approval.

---

## Design-requirement traceability

| Constraint | Plan section / task |
| --- | --- |
| Projection safety | Mandatory §1; AC-I1-5/5b/5c; Task 1–2 |
| Nested id_sequences | Mandatory §2; empty template; AC-I1-2 |
| O_EXCL lock + unlock --force | Mandatory §3; AC-I1-4; tests |
| Quarantine + repair | Mandatory §4; AC-I1-3/12 |
| Symlink confinement | Mandatory §5; AC-I1-10 |
| Claim enums/defaults | Mandatory §6; AC-I1-11; schemas.md |
| Scope: no import-catalog, no kit.py, frozen scanners, additive tests | Mandatory §8; Global Constraints |

---

## Remaining unresolved issues

1. **Optional `evidence-registry.projected.md`:** Plan allows warning-only **or** side-file projection when unmarked registry exists. Implementer should prefer writing `evidence-registry.projected.md` so evidence projection is not lost; exact choice is fixed at implementation as: **always write side-file when skipping unmarked registry** (recommended default). Confirm during I1 impl if stderr-only is preferred instead — **recommended: write side-file + warn**.
2. **Cross-host stale PID checks:** `os.kill(pid, 0)` is best-effort on the same machine; lock from another host relies on TTL only — documented limitation.
3. **`repair` CLI flag spelling:** use `repair --store claims` ; destructive confirm flag name `--yes` vs `--i-know-this-destroys-data` — implement as `--yes` for brevity, require it for repair.
4. **Whether `project` needs the write lock:** Yes — treat as writer when creating/updating projection files.
5. **Amany / benchmark / supervised / verification:** still out of I1; no change.

---

## Stop condition

This amended plan is **not** authorization to edit code or start subagents. Implementation starts only after the user explicitly approves **this** amended I1 plan. I2–I8 remain unauthorized.
