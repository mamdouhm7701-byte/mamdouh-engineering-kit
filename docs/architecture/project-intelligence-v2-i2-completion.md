# Project Intelligence v2 — I2 Completion Report

**Status:** **FULLY CLOSED**  
**Date:** 2026-12-08  
**Scope:** Verification & Freshness only (no I3–I8, no operation tracing)

## What changed

Added evidence lifecycle CLIs, live-hash freshness detection with scoped claim invalidation, append-only verification records, verifier isolation packs, I2 migration, and role/docs/tests. Default PI/DPI runs remain unchanged (I2 commands are opt-in).

## Why

Make knowledge claims trustworthy over time: detect when sources move out from under claims without asserting semantic falsehood, and require independent VER decisions for verified/rejected outcomes.

## Files created

| Path |
| --- |
| `skills/global/deep-project-intelligence/state-templates/empty/verifications.json` |
| `skills/global/deep-project-intelligence/roles/verification.md` |
| `tests/test_project_state_i2.py` |
| `docs/architecture/project-intelligence-v2-i2-completion.md` |

## Files modified

| Path |
| --- |
| `skills/global/deep-project-intelligence/project_state.py` |
| `skills/global/deep-project-intelligence/state-templates/schemas.md` |
| `skills/global/deep-project-intelligence/state-templates/README.md` |
| `skills/global/deep-project-intelligence/roles/README.md` |
| `skills/global/deep-project-intelligence/reference.md` (§19 update + §20) |
| `skills/global/deep-project-intelligence/SKILL.md` (opt-in I2 pointer) |
| `tests/test_universal_understanding.py` (additive I2 asserts) |
| `docs/architecture/project-intelligence-v2-i2-plan.md` (status → approved/implemented) |
| `docs/architecture/project-intelligence-v2-design.md` (prior planning updates retained) |

## Acceptance criteria

| ID | Criterion | Result | Evidence |
| --- | --- | --- | --- |
| AC-I2-1 | `add-evidence` fingerprints + claim_deps, same-lock | **PASS** | `test_ac_i2_1_add_evidence_fingerprints_and_deps` |
| AC-I2-2 | Scoped invalidation; unrelated preserved | **PASS** | `test_ac_i2_2_scoped_invalidation_on_change` |
| AC-I2-3 | Delete → path_missing; verified → stale not rejected | **PASS** | `test_ac_i2_3_delete_verified_becomes_stale_not_rejected` |
| AC-I2-4 | Only record-verification sets verified/rejected/…; freshness cannot | **PASS** | `test_ac_i2_4_*` |
| AC-I2-4b | partially_verified content change → stale | **PASS** | `test_ac_i2_partially_verified_content_change_stale` |
| AC-I2-5 | Verifier pack allowlist/forbidden; no investigator/benchmark leakage; no VER seq | **PASS** | `test_ac_i2_5_verifier_pack_isolation` |
| AC-I2-6 | migrate-i2 / init creates verifications; preserves claims | **PASS** | `test_ac_i2_6_migrate_i2_additive`, `test_init_creates_verifications`, closure migrate fixture |
| AC-I2-7 | Corrupt verifications quarantine + repair | **PASS** | `test_ac_i2_7_corrupt_verifications_quarantine_and_repair` |
| AC-I2-8 | All I1 tests PASS; scanners frozen | **PASS** | Full suite 89 OK; git clean on frozen paths |
| AC-I2-9 | Default PI/DPI does not require freshness/verify | **PASS** | PI `SKILL.md` has no I2 CLIs; DPI marks I2 optional / not required |

## Final closure regression (2026-12-08)

### Unit tests (outside restricted sandbox)

```bash
python3 -m unittest \
  tests.test_project_state \
  tests.test_project_state_i2 \
  tests.test_universal_understanding \
  tests.test_deep_inventory \
  tests.test_discover \
  tests.test_team_grade_docs \
  tests.test_understanding_reports \
  -v
# Ran 89 tests in 11.088s — OK
# UNIT_EXIT:0
```

### Kit validation

```bash
./scripts/validate-kit.sh
# Validated 24 skills, 25 rules, 9 agents.
# VALIDATE_EXIT:0
```

### I1 state compatibility (fresh + migrate fixtures)

Closure script (temp repos, this session):

| Check | Result |
| --- | --- |
| Fresh `init` creates full I2 store set including `verifications.json` | **PASS** |
| Fresh `validate` OK; `src/` bytes unchanged | **PASS** |
| Legacy I1 layout (no `verifications.json`, minimal evidence fields) fails `validate` until migrate | **PASS** |
| `migrate-i2` creates `verifications.json`, backfills evidence defaults, **does not** rewrite `claims.json`, preserves evidence id/path/fingerprint | **PASS** |
| Post-migrate `validate` OK | **PASS** |
| Script exit | `COMPAT_HISTORY_OK` / `COMPAT_EXIT:0` |

### Verification history integrity

| Check | Result |
| --- | --- |
| First `VER-####` row unchanged after second `record-verification` | **PASS** |
| Both VER decisions retained after `check-freshness` (source mutated → claim stale) | **PASS** |
| Evidence row retained (not discarded) | **PASS** |

## Verifier isolation — enforced vs best-effort

I2 does **not** provide hard security isolation. Boundaries:

### Technically enforced by Python (`project_state.py`)

| Boundary | Mechanism |
| --- | --- |
| Pack contents | `write-verifier-pack` writes only `brief.md`, `allowlist.txt`, `forbidden.txt`, `pack_manifest.json` |
| No investigator `observed` prose in pack brief | Omitted by pack builder |
| No benchmark requirements / reconciliation / investigator note **bodies** copied into pack | Pack builder never copies those files; asserts they are absent from pack dir |
| Forbidden paths listed in pack | Always includes default forbidden relative paths |
| Allowlist excludes forbidden paths | Filtered before write |
| Pack dir naming | Timestamp `VERPACK-<claim>-<UTC>`; does **not** consume `VER` sequence |
| VER recording refuses forbidden reinspected/allowlist paths | `path_is_forbidden` gate |
| VER `verified`/`partially_verified` requires live readable reinspected paths | Missing/unreadable → fail |
| VER `verified`/`partially_verified` refuses linked evidence with mismatched content fingerprint | Stale fingerprint → fail |
| `forbidden_paths_respected` must be true on recorded decisions | Schema + CLI gate |
| Append-only VER history | Decisions appended; freshness does not rewrite prior VER rows |

### Depend on agent / orchestrator / product context (not enforceable in Python)

| Boundary | Reality |
| --- | --- |
| Fresh Task/subagent with no investigator transcript | Instructional (`roles/verification.md`); harness/process isolation is best-effort |
| Verifier does not open FORBIDDEN files on disk | Agent discipline; filesystem still readable if the agent ignores the brief |
| Verifier does not paste investigator conclusions into rationale | Orchestrator must not inject them; model may still have session memory |
| Semantic judgment (`sources_support_claim`) | Agent-supplied; Python does not prove claim truth |
| Same-machine residual visibility | Cursor/UI session memory, vendor logging, mis-pasted briefs — outside kit control |

**Do not claim:** sandboxing, MAC/DAC confinement, cryptographic attestation of verifier blindness, or that FORBIDDEN paths are unreadable to the model.

## Frozen / application source / default behavior

| Artifact | Status | Evidence |
| --- | --- | --- |
| `skills/global/project-intelligence/discover.py` | **unchanged** | empty `git diff` / `git status --short`; sha256 `8dcf4036…` |
| `skills/global/deep-project-intelligence/inventory.py` | **unchanged** | empty git status; sha256 `a686e0d2…` |
| `scripts/kit.py` | **unchanged** | empty git status; sha256 `f0195947…` |
| Target application source | Untouched by kit writes | Closure fixtures: only `docs/deep-analysis/**` (+ intentional test mutations of temp `src/`); production app trees not modified |
| Default `/project-intelligence` | Unchanged; no I2 CLI references in PI `SKILL.md` | `DEFAULT_PI_DPI_OK` |
| Default DPI full run | Inventory-first; I2 marked optional / not required | `DPI_ORDER_OK`; SKILL § Phase 0 |

## Known limitations (unchanged by closure)

1. Isolation is best-effort beyond the Python gates above.
2. Rename heuristic off; `candidate_moves` empty.
3. Line ranges advisory; freshness uses whole-file hashes.
4. Freshness does not auto-heal stale claims when files later rematch (re-VER required).
5. No investigation enqueue (I3); no E2E operation tracing.
6. Pre-I2 dirs without `verifications.json` need explicit `migrate-i2` before `validate`.

## Closure defects

None discovered during final regression. **No implementation changes** in this closure pass.

## I3–I8

**Not started.**
