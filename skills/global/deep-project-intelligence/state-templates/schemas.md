# I1+I2 State Schemas

<!-- kit:mamdouh-engineering-kit -->

`schema_version` for all stores: `pi-v2.0`.

## `id_sequences.json` (locked)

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

IDs: `{KIND}-{n:04d}` after increment (first CLM → `CLM-0001`).  
Verifier **pack** directories use timestamps (`VERPACK-CLM-####-<UTC>`) and do **not** consume `VER`.

## `claims.json`

Required top-level: `schema_version`, `claims` (array).

### Claim fields

| Field | Required | Notes |
| --- | --- | --- |
| id | yes | `CLM-####` |
| title, description, category, module | yes | |
| source_type | yes | enum |
| evidence_ids | yes | array; default `[]` |
| confidence | yes | enum; default `low` |
| verification_status | yes | enum; default `unverified` |
| freshness | yes | enum; default `fresh` |
| source_fingerprint | yes | default `""` |
| dependencies | yes | array; default `[]` |
| last_verified_at | yes | default `null` |
| notes | yes | default `""` |
| legacy_labels | yes | object; default `{}` |
| origin | yes | object |

### Enums (reject invalid)

- **category:** Architecture, Module, Component, UI Action, Execution Flow, API, Controller, Service, Business Rule, Database, Stored Procedure, Data Mutation, Integration, Background Job, Security, Configuration, Failure Scenario, Recovery, Performance, Operational Behavior
- **source_type:** implementation, documentation, inference, runtime, human
- **confidence:** high, medium, low
- **verification_status:** verified, partially_verified, unverified, rejected, conflicted, stale
- **freshness:** fresh, possibly_stale, stale

**I2 rule:** Only `record-verification` may set `verified` / `partially_verified` / `rejected` / `conflicted`. `check-freshness` may set `stale` when prior verification is no longer trusted. Source change never auto-`rejected`.

## `evidence.json`

`{ "schema_version", "updated_at", "evidence": [] }`

### Evidence row fields (I2)

| Field | Notes |
| --- | --- |
| id | `EVD-####` |
| kind | source_excerpt, config, test, trace_segment, doc_section, git_history, absence_search, sql_object, job_registration, integration_call |
| path | repo-relative POSIX |
| symbol, line_start, line_end | optional |
| content_fingerprint | `sha256:…` of file bytes |
| path_fingerprint | hash of normalized path string |
| observed | note (not proof for verifier) |
| supports_claim_ids | claim links |
| layer | frontend, backend, database, job, integration, config, test, unknown |
| provenance | investigation, verification, import, human, sync |
| validity | valid, path_missing, content_changed, symbol_unresolved, integrity_failed, superseded |
| collected_by, collected_at | |
| last_integrity_check_at, last_verified_at | |
| notes | |

I1 rows missing I2 fields are valid; `migrate-i2` backfills defaults without deleting rows.

## `claim_deps.json`

`{ "schema_version", "updated_at", "deps": [] }`

Dep row: `claim_id`, `evidence_ids`, `paths`, `symbols`. Updated by `add-evidence`. Freshness invalidates only claims linked here or via evidence.

## `fingerprints.json`

`{ "schema_version", "updated_at", "repo_fingerprint", "files": {} }`

Checkpoint sync is optional supplement. **Freshness primary:** live file hashes in `check-freshness`.

## `verifications.json` (I2)

`{ "schema_version", "updated_at", "decisions": [] }`

Decision: `id` (`VER-####`), `claim_id`, `investigation_id`/`execution_id` (nullable until I3), `result` ∈ verified | partially_verified | unverified | rejected | conflicted (**not** stale), `checks`, `reinspected_paths`, `allowlist_paths`, `forbidden_paths_respected` (must be true), `rationale`, `verifier_run_id`, `decided_at`.

History is append-only.

## `run.json`

status ∈ idle | running | interrupted | corrupt

## `aliases.json`

Label migration map used by projections.
