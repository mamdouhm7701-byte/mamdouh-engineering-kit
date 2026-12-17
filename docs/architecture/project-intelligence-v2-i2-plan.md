# Project Intelligence v2 — I2 Verification & Freshness Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans **only after explicit I2 plan approval**. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make knowledge claims trustworthy over time by (1) completing the evidence lifecycle, (2) recording independent verification decisions, and (3) deterministically detecting when source changes make claims *possibly stale*—without claiming semantic falsehood and without implementing end-to-end operation tracing yet.

**Architecture:** Extend I1 `project_state.py` and state under `docs/deep-analysis/state/`. Python enforces integrity, freshness marking, verification *records*, and access helpers. Semantic judgment (does this evidence support the claim?) remains an isolated verifier agent guided by `roles/verification.md`. JSON remains authoritative; Markdown stays projection.

**Tech Stack:** Python 3 stdlib only. No new packages.

**Design refs:** [`project-intelligence-v2-design.md`](project-intelligence-v2-design.md) (Gate B + I2 design notes), I1 closed implementation (`project_state.py`, `tests/test_project_state.py`).

**Plan status:** APPROVED, implemented, and **FULLY CLOSED** after final regression (2026-12-08). §14 decisions locked as approved.

**Out of scope for I2:** I3–I8 (investigation queue, gap engine, benchmark, scenarios, incremental mode UX, remaining role briefs); `import-catalog`; modifying `discover.py` / `inventory.py` / `scripts/kit.py`; target application source edits; full UI→DB→job execution tracing.

---

## 0. I1 baseline (what exists — do not assume more)

| Capability | I1 status |
| --- | --- |
| `claims.json` with `verification_status` / `freshness` enums | Present; defaults `unverified` / `fresh` |
| `evidence.json` store | Empty shell; no `add-evidence` CLI; minimal fields |
| `claim_deps.json` | Empty shell; no writers |
| `fingerprints.json` + `sync-fingerprints` | Reads `.checkpoint.json` only |
| `verifications.json` | **Not created** on init (ID kind `VER` reserved) |
| Auto mark stale on file change | **Missing** |
| Independent verifier role brief | **Missing** (`roles/README.md` stub only) |
| Promotion to `verified` | Blocked by policy text; not enforced by a VER store |

---

## 1. Primary objective (operational framing)

I2 answers: **“Which claims are still backed by current sources, which need re-checking, and which have been independently verified?”**

This is the trust layer required before later increments can assemble ERP operation traces (frontend → API → services → procedures → tables → jobs → integrations). I2 **prepares** evidence with optional `layer` tags and dependency paths; it does **not** implement operation tracing.

---

## 2. Evidence lifecycle (I2)

### 2.1 Canonical evidence fields (additive on I1)

Extend each evidence row (see design §5.3). Required for **new** evidence written by I2 CLIs:

| Field | Purpose |
| --- | --- |
| `id` | `EVD-####` |
| `kind` | Evidence type |
| `path` | Repo-relative POSIX source identity/location |
| `symbol` | Optional symbol |
| `line_start` / `line_end` | Optional; omit if unknown |
| `content_fingerprint` | Integrity of file/excerpt bytes |
| `path_fingerprint` | Hash of normalized path string |
| `observed` | What was observed (human/agent note) |
| `supports_claim_ids` | Claims this evidence backs |
| `layer` | frontend/backend/database/job/integration/config/test/unknown |
| `provenance` | investigation/verification/import/human/sync |
| `validity` | valid/path_missing/content_changed/symbol_unresolved/integrity_failed/superseded |
| `collected_by` / `collected_at` | Provenance timestamps |
| `last_integrity_check_at` | Last freshness/integrity run |
| `last_verified_at` | Last time a VER decision referenced this evidence |
| `notes` | Free text |

**Migration:** Existing I1 empty arrays remain valid. When loading evidence missing I2 fields, treat defaults: `validity=valid`, `layer=unknown`, `provenance=investigation`, timestamps `null`. Optional `project_state.py migrate-i2` (or implicit on `init`/`validate --repair-fields`) backfills defaults **without** changing IDs or deleting rows.

### 2.2 Python vs agent

| Concern | Enforceable in Python | Agent instruction |
| --- | --- | --- |
| Path confinement, atomic write, lock | Yes | — |
| Compute `content_fingerprint` from file bytes | Yes (read-only open) | — |
| Detect path missing / content changed | Yes | — |
| Choose correct `symbol` / line range | Partial (optional heuristic later) | Primary |
| Write truthful `observed` | No | Yes |
| Mark `layer` for FE/BE/DB/job/integration | Default `unknown` in CLI | Yes when known |

### 2.3 CLIs (I2)

- `add-evidence` — allocate `EVD`, fingerprint path, link claims, update `claim_deps` under same lock as ID+insert.
- `check-freshness` — compare fingerprints; update evidence `validity` + claim `freshness` / conditional `verification_status=stale`.
- `record-verification` — append `VER-####` decision; apply claim status per rules below.
- `migrate-i2` — ensure `verifications.json` exists; backfill evidence defaults.

---

## 3. Claim verification (I2)

### 3.1 States (unchanged enum set)

`verified` | `partially_verified` | `unverified` | `rejected` | `conflicted` | `stale`

### 3.2 Rules (binding)

1. **No automatic promotion to `verified`.** Neither `check-freshness` nor `add-claim` / `add-evidence` may set `verified`.
2. **Only `record-verification`** (applying a VER decision) may set `verified`, `partially_verified`, `rejected`, or `conflicted`.
3. **`stale` on claims** may be set by `check-freshness` when previously verified/partially_verified evidence is content-changed or path-missing — meaning “prior verification no longer trusted,” **not** “claim is false.”
4. **`rejected` / `conflicted`** require verifier rationale + checks object; never inferred from hash mismatch alone.
5. Investigating agents may leave claims `unverified` and attach evidence; they must not write VER decisions.

### 3.3 `verifications.json` (create on init/migrate)

Use design §5.6 shape. I2 clarifications:

- `investigation_id` / `execution_id` may be `null` until I3.
- `result` ∈ same set as claim verification statuses except claims use `stale` from freshness; VER `result` should be one of `verified` | `partially_verified` | `unverified` | `rejected` | `conflicted` (not `stale` — stale is freshness-driven).
- `reinspected_paths` must be non-empty for `verified` / `partially_verified` / `rejected` / `conflicted`.
- `allowlist_paths` recorded on the VER row for audit.
- `forbidden_paths_respected`: boolean; must be true for accepted records.

### 3.4 Applying a VER decision to a claim

| VER result | Claim updates |
| --- | --- |
| `verified` | `verification_status=verified`, `confidence` ≥ medium only if checks all true; `freshness=fresh`; `last_verified_at=now` |
| `partially_verified` | status partial; freshness fresh; last_verified_at=now |
| `rejected` | status rejected; do not clear evidence |
| `conflicted` | status conflicted |
| `unverified` | status unverified (reopen) |

Python validates structural checks; agent supplies semantic judgment.

---

## 4. Freshness detection (I2)

### 4.1 Algorithm (`check-freshness`)

Under write lock:

1. Optionally `sync-fingerprints` from checkpoint (read-only consume) **and/or** hash each path referenced by evidence / claim_deps directly from disk (preferred for accuracy when checkpoint stale).
2. For each evidence row with a `path`:
   - If file missing → `validity=path_missing`.
   - Else compute current content hash; if ≠ `content_fingerprint` → `validity=content_changed`.
   - Else → `validity=valid`; set `last_integrity_check_at`.
3. Build affected claim set = claims listed in `supports_claim_ids` ∪ claims whose `claim_deps.paths` intersect changed/missing paths ∪ claims whose `evidence_ids` reference affected evidence.
4. For affected claims only:
   - Set `freshness=possibly_stale` if was `fresh` and not previously verified.
   - Set `freshness=stale` if was already `possibly_stale`/`stale` or if `verification_status` in `{verified, partially_verified}` (also set `verification_status=stale`).
5. **Do not** modify claims outside the affected set.
6. Emit a machine-readable summary (stdout JSON or `state/freshness_report.json` optional — prefer stdout + optional `--write-report` under state/).

### 4.2 Moved files

I2 does **not** auto-resolve renames. Missing path → `path_missing` + claim freshness update. Recording a replacement path is a new evidence row (agent/human). Unresolved decision if hash-identical file appears elsewhere may be noted in report as `candidate_moves` heuristic (**optional**, off by default).

### 4.3 New files

New files do not stale existing claims. They may appear in fingerprint sync for later discovery (I3/I4/I7).

---

## 5. Verification isolation (I2)

### 5.1 Artifacts

- `roles/verification.md` — verifier brief: fresh Task/subagent; inputs allowed/forbidden; must re-open sources; document isolation limits (design §9).
- `project_state.py write-verifier-pack --claim CLM-…` — writes `state/verifier_packs/VERPACK-…/` containing:
  - `brief.md` (claim text, evidence ids/paths/symbols/lines, allowlist, forbidden list)
  - `allowlist.txt`
  - `forbidden.txt` (always includes `state/benchmark/requirements.json`, `reconciliation.json`, investigator notes if present)
  - **Does not** include investigator chat or expected benchmark answers

### 5.2 Python vs agent

| Isolation rule | Python | Agent |
| --- | --- | --- |
| Pack excludes benchmark requirements file contents | Yes | Must not open FORBIDDEN paths |
| Fresh subagent | No (harness) | Orchestrator instruction |
| Re-inspect sources on allowlist | Can verify paths exist/hashes | Must read and judge |
| No investigator conclusions in pack | Yes (pack builder omits) | Must not paste them |

---

## 6. Operational knowledge (prepare, do not implement tracing)

I2 supports future ERP operation understanding by:

- Tagging evidence with `layer` (frontend/backend/database/job/integration/…).
- Keeping `claim_deps.paths` / `symbols` accurate so freshness invalidation follows real dependencies.
- Preferring evidence kinds `sql_object`, `job_registration`, `integration_call` when applicable.

I2 does **not** build execution-trace graphs or scenario runners (I6/I7).

---

## 7. Compatibility & migration

1. Preserve all I1 files and behaviors (`init`, lock, project rules, claim defaults).
2. `schema_version` remains `pi-v2.0`; I2 fields are additive.
3. `init` / `migrate-i2` creates `verifications.json` if missing: `{schema_version, updated_at, decisions:[]}`.
4. Default `/project-intelligence` and DPI without v2 flags unchanged; freshness/verify CLIs are opt-in.
5. Frozen: `discover.py`, `inventory.py`; do not modify `kit.py` unless demonstrated failure.
6. Target app source read-only (hash/read only).
7. Projection: extend `knowledge-claims.md` columns if needed; preserve manual/unmarked evidence-registry rules from I1.

---

## 8. Enforceable vs instructional summary

| Mechanism | Owner |
| --- | --- |
| Evidence fingerprints + validity | Python `check-freshness` / `add-evidence` |
| Claim freshness / stale-from-change | Python |
| VER append + status apply rules | Python `record-verification` |
| Block verified without VER | Python (reject direct status set APIs) |
| Semantic support judgment | Verifier agent |
| Isolation / no leakage | Pack builder (Python) + role brief (agent) + orchestrator |
| Operation end-to-end tracing | Later increments |

---

## 9. File map (expected on approval)

| Path | Action |
| --- | --- |
| `skills/global/deep-project-intelligence/project_state.py` | Extend: evidence CRUD, freshness, verification, migrate, verifier-pack |
| `skills/global/deep-project-intelligence/state-templates/schemas.md` | Document I2 fields |
| `skills/global/deep-project-intelligence/state-templates/empty/verifications.json` | New empty shape |
| `skills/global/deep-project-intelligence/state-templates/empty/evidence.json` | Show I2 optional fields in example row comments/docs |
| `skills/global/deep-project-intelligence/roles/verification.md` | Create |
| `skills/global/deep-project-intelligence/roles/README.md` | Note verification brief shipped |
| `skills/global/deep-project-intelligence/reference.md` | §20 Verification & Freshness |
| `skills/global/deep-project-intelligence/SKILL.md` | Short optional pointer (keep ≤500 lines) |
| `tests/test_project_state_i2.py` (or extend `test_project_state.py`) | New I2 matrix |
| `tests/test_universal_understanding.py` | Additive asserts only |
| `docs/architecture/project-intelligence-v2-design.md` | Already updated for I2 notes |
| `discover.py` / `inventory.py` / `kit.py` | **Do not modify** |

---

## 10. Acceptance criteria (draft)

- **AC-I2-1:** `add-evidence` creates `EVD-####` with fingerprints; updates `claim_deps`; same-lock allocate+insert.
- **AC-I2-2:** `check-freshness` marks only dependent claims when a referenced file changes; unrelated claims unchanged.
- **AC-I2-3:** Deleted referenced file → evidence `path_missing`; dependent verified claim → `freshness=stale` and `verification_status=stale` (not `rejected`).
- **AC-I2-4:** `record-verification` required to set `verified`/`rejected`/`conflicted`/`partially_verified`; freshness tool cannot set `verified`.
- **AC-I2-5:** Verifier pack contains allowlist/forbidden; forbidden includes benchmark requirements path; pack omits investigator narrative files.
- **AC-I2-6:** `migrate-i2` / init creates `verifications.json` without wiping claims/evidence.
- **AC-I2-7:** Corrupt verifications.json quarantines like I1; repair available.
- **AC-I2-8:** All I1 tests remain PASS; no weakened asserts; scanners frozen.
- **AC-I2-9:** Default PI/DPI path does not require running freshness/verify.

---

## 11. Test matrix (draft)

| Test | Proves |
| --- | --- |
| Evidence add + fingerprint match | Integrity on create |
| Mutate file → freshness affects dependent claim only | Scoped invalidation |
| Delete file → path_missing + stale verified claim | Deletion path |
| Unrelated claim preserved | No global stale |
| check-freshness cannot set verified | No auto-verify |
| record-verification applies statuses | VER pipeline |
| Verifier pack forbidden paths | Isolation artifact |
| migrate-i2 additive | Compatibility |
| Corrupt verifications quarantine | Recovery |
| Full I1 regression suite | No regressions |
| Multiprocess lock still green | I1 hardening retained |

---

## 12. Implementation tasks (high level — after approval)

1. Schemas/templates + migrate/init `verifications.json`.
2. `add-evidence` + claim_deps updates + tests.
3. `check-freshness` algorithm + tests (change/delete/unrelated).
4. `record-verification` + ban auto-verify + tests.
5. `roles/verification.md` + `write-verifier-pack` + pack tests.
6. Reference/SKILL pointers; additive universal tests; full regression.

---

## 13. Risks and trade-offs

| Risk | Mitigation |
| --- | --- |
| Hash change ≠ false claim | Separate freshness from rejected |
| Line-range drift false positives | Prefer file-level fingerprint; line ranges advisory |
| Agents still stamp verified in Markdown only | Proof reports must cite VER ids; JSON authority |
| Isolation is best-effort | Document limits; pack FORBIDDEN list |
| Checkpoint vs live hash mismatch | Prefer live hash in check-freshness |
| Scope creep into tracing/queue | Explicit out of scope |

---

## 14. Unresolved decisions (need approval with this plan)

1. **Live file hash vs checkpoint-only** for freshness — **recommend live hash** of evidence paths (checkpoint optional supplement).
2. **Optional rename heuristic** (`candidate_moves`) — **recommend off by default** in I2.
3. **`freshness_report.json` on disk** vs stdout only — **recommend `--write-report` optional**.
4. **Should `partially_verified` claims become `stale` on content change** the same as `verified`? — **recommend yes**.
5. **Verifier pack ID scheme** — `VERPACK-####` via sequences or derive from claim id + timestamp? — **recommend timestamp folder under `verifier_packs/` without consuming VER sequence** (VER ids reserved for decisions).

---

## 15. Stop condition

This plan does **not** authorize implementation. Wait for explicit approval of this I2 plan (and answers to §14). Do not start I3–I8.
