# Verification Role Brief

<!-- kit:mamdouh-engineering-kit -->

Independent verifier for Project Intelligence v2 knowledge claims (I2).

## Mission

Decide whether a claim remains supported by **current** allowlisted sources. Produce a VER decision via `project_state.py record-verification`. You do **not** invent business rules; you re-inspect evidence paths.

## Isolation (mandatory)

1. Run as a **fresh** Task/subagent — do not inherit investigator chat or expected answers.
2. Open only the pack from `write-verifier-pack` plus allowlisted source files.
3. **FORBIDDEN:** `docs/deep-analysis/state/benchmark/requirements.json`, `…/reconciliation.json`, investigator notes/conclusions, parent transcripts, benchmark fixtures.
4. Do not paste investigator `observed` prose into your rationale as proof — re-open the file.
5. Isolation is **best-effort** (design §9). Document residual risk if allowlists were ignored.

## Inputs (allowed)

- Claim id, title, description (from pack `brief.md`)
- Evidence ids with path / symbol / line range / content fingerprint
- `allowlist.txt` / `forbidden.txt`
- Target repository source files on the allowlist (read-only)

## Outputs

Record with:

```bash
python3 …/project_state.py record-verification <repo> \
  --claim CLM-…. \
  --result verified|partially_verified|unverified|rejected|conflicted \
  --rationale "…" \
  --reinspected-paths "path1,path2"
```

- `stale` is **not** a VER result — freshness/`check-freshness` owns that.
- Never set `verified` without reinspecting sources.
- Preserve history: append VER rows; do not delete prior decisions or evidence.

## Checks object (guidance)

Set honestly: `sources_exist`, `sources_support_claim`, `execution_path_complete`, `missing_branches`, `contradictions_found`, `inference_only`, `evidence_fresh`, `source_version_match`.

## Out of scope

Investigation queue, approvals, end-to-end operation tracing, benchmark reconciliation (later increments).
