# Release Audit — Deep Project Intelligence

- Audit date: 2026-12-07
- Repository: `/Users/moelshaer/skills` (`mamdouh-engineering-kit`, `VERSION` `1.1.0`)
- State audited: local commit `2b35044` (on top of `7058089`, ahead of `origin/main` at `5d8d78e`). Changes in `skills/global/deep-project-intelligence/inventory.py`, `skills/global/deep-project-intelligence/SKILL.md`, and `tests/test_deep_inventory.py` are included in that commit, and the push is gated by the pre-push review stamp.

## 1. Specification Audit (`docs/specs/deep-project-intelligence.md`)

| Criterion | Status | Evidence |
| --- | --- | --- |
| AC-1 `SKILL.md` valid, under 500 lines, stack-neutral, 9 phases, 0..N doc sources | PASS | `[VERIFIED]` `SKILL.md` is 108 lines with `name: deep-project-intelligence`, a `kit:mamdouh-engineering-kit` marker, and Step 0 plus Phases 1–9. `./scripts/validate-kit.sh` exit `0`: `Validated 24 skills, 25 rules, 9 agents.` |
| AC-2 `reference.md` schemas for `docs/unified/` and the `docs/deep-analysis/` files | PASS | `[VERIFIED]` `reference.md` defines the statuses (§1), evidence tags (§2), deliverable templates (§3.1–§3.14), and the `docs/unified/` concept map (§4). |
| AC-3 `inventory.py` is stdlib-only, read-only for sources, refuses unsafe output, excludes secrets and binaries | PASS, with limits | `[VERIFIED]` by `test_ac3_*`: unsafe-output refusal, secret names (`.env`, keys, root-level `credentials`), symlink to a secret, dangling and outside symlinks, a symlink into `.git/config` or into the output folder (excluded), UTF-16 SQL, SQL over 512 KB, and saved doc sources that are hidden, the parent folder itself, or outside the repo's sibling area (not read). Hidden directories not on the allowlist are skipped at walk time; `.aws/credentials` is not read because its directory is skipped, not because a suffix rule matched it. |
| AC-4 0/1/2+ doc sources, `--include-siblings`, resume, change detection, corrupt checkpoint, manual preservation | PASS, with limits | `[VERIFIED]` by `test_ac4_*`. A missing stored hash counts as changed. A corrupt or incomplete `.checkpoint.json` (truncated, non-UTF-8, or without a `files` map) fails closed: the run refuses and no status is carried forward. `--refresh` rebuilds non-manual rows as `Discovered`. Foreign JSON is always refused, even with `--refresh`. Statuses from a manual registry under `--refresh` become `Requires Further Investigation` because the registry stores no hash. Resume across two runs is tested. A real mid-run interruption (process kill) is **not** tested. |
| AC-5 `EXPECTED_SKILLS = 24` and tests pass | PASS | `[VERIFIED]` `scripts/kit.py` sets `EXPECTED_SKILLS = 24`. See §4 for the test run. |
| AC-6 Workflow, rule, and agent integration | PASS | `[VERIFIED]` `engineering-workflows/SKILL.md`, `rules/documentation-standards.mdc`, and `agents/documentation-engineer.md` reference `docs/unified/` and `docs/deep-analysis/`. |
| AC-7 Guides, Arabic HTML guide, PDF rebuild | PARTIAL | `[VERIFIED]` docs are updated and `docs/kit-guide-ar.pdf` was regenerated with headless Chrome. `[NOT RUN]` automated test: no test covers the PDF or the install paths in the Deep feature, so these rest on manual checks. |

## 2. Skill and Integrity Audit

- `[VERIFIED]` Phase 7 blocks `docs/unified/` while any in-scope item is `Not Started`, `Discovered`, `Opened`, `Partially Analyzed`, or `Requires Further Investigation` (`SKILL.md`).
- `[VERIFIED]` An analyzed status (`Opened`, `Partially Analyzed`, `Fully Analyzed`) is accepted only while the file's current SHA-256 equals `seen_sha256`, the hash the tool last acknowledged for that row in `.checkpoint.json`. The registry stores no hash, so this is the only proof of unchanged content. A missing hash counts as changed (`test_ac4_missing_hash_counts_as_changed`). Otherwise the row becomes `Requires Further Investigation`.
- `[VERIFIED]` The tool acknowledges a new hash only when it writes or keeps a status that is not an analyzed claim (for example after it sets `Requires Further Investigation`). A manual registry is never rewritten, so for a manual registry the old acknowledged hash is kept and the drift stays visible until the content matches again (`test_ac4_manual_registry_drift_is_not_hidden_on_next_run`). A non-manual registry gets `Requires Further Investigation` written, and a later agent update to `Fully Analyzed` is accepted against the current content (`test_ac4_non_manual_drift_then_reanalysis_is_accepted`).
- `[VERIFIED]` Limitation: the tool cannot tell whether an agent analyzed the content it currently sees. It only checks that the content matches the last acknowledged hash. The agent must run the tool after each batch so the acknowledged hash reflects the content it analyzed.
- `[VERIFIED]` A file that becomes binary after analysis becomes `Excluded With Reason` (`test_ac4_file_that_became_binary_is_excluded_not_fully_analyzed`). `[NOT RUN]` An unreadable (permission-denied) file is not covered by a test; it only reaches the `read_or_fail` path in code.
- `[VERIFIED]` Corrupt or incomplete checkpoint: fail closed unless `--refresh` (`test_ac4_corrupted_checkpoint_fails_closed_and_refresh_resets`, `test_ac4_checkpoint_without_file_list_is_corrupt_and_refresh_only`).
- `[VERIFIED]` Foreign checkpoint JSON is refused even with `--refresh` (`test_ac4_refresh_never_overwrites_foreign_checkpoint`).
- `[VERIFIED]` Saved doc-source paths from `.checkpoint.json` are reused only when they are strictly under the repo, or strictly under the repo's parent when that parent is not the filesystem root. The parent folder itself is rejected, and so is any path with a hidden or ignored component (`test_ac3_saved_doc_sources_reject_hidden_and_parent_root`, `test_ac3_saved_doc_source_outside_allowed_roots_is_not_read`).
- `[VERIFIED]` In-repo symlinks to hidden or ignored folders (for example `.git/config`) and to the output folder are excluded (`test_ac3_symlink_into_git_and_secret_named_root_file`, `test_ac3_symlink_into_output_folder_is_not_listed`).
- `[VERIFIED]` `write_atomic()` removes its temp file when the replace fails (`test_ac4_atomic_write_leaves_no_temp_files_on_failure`, which forces `os.replace` to raise). It keeps the existing file's mode, or uses `0o666 & ~umask` for a new file. The descriptor is closed by `fdopen` before the chmod.

## 3. Integration Audit

- `[VERIFIED]` `scripts/kit.py` `verify_install` checks that the files listed in `installed-manifest.json` exist. It does not check the `deep-project-intelligence` name or its content.
- `[NOT RUN]` Machine install and project install were run manually earlier in the session. The installer test suite runs the install, but no test asserts that the Deep skill's three files are installed.
- `[NEEDS INVESTIGATION]` `rules/engineering-workflow.mdc` checks `docs/project-context/projects.md` only. It does not mention the `docs/unified/` fallback when `docs/project-context/` is absent. No conflicting behavior was found.

## 4. Test Execution Results (this session)

- `./scripts/validate-kit.sh`: exit `0`, `Validated 24 skills, 25 rules, 9 agents.`
- `python3 -m unittest tests.test_discover tests.test_installer tests.test_pre_push tests.test_deep_inventory`: `Ran 45 tests`, `OK (skipped=1)`. The skip is `test_windows_scripts_parse_when_powershell_exists` because `pwsh` is not installed on macOS. `tests.test_deep_inventory` alone: `Ran 26 tests`, `OK`.

## 5. Findings From This Audit and Their Status

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| 1 | Changed file kept `Fully Analyzed` after checkpoint recovery, or when the hash was missing | High | Fixed: missing hash = changed; corrupt or incomplete checkpoint fails closed; tested |
| 2 | Non-UTF-8 checkpoint crashed the run | Medium | Fixed: `errors="replace"` and `OSError` handling; tested |
| 3 | Recovery silently dropped external doc-source rows | Medium | Fixed: saved sources are reused only under the root rule, otherwise dropped; tested |
| 4 | Checkpoint doc-source paths were trusted (`/private/...` read; `.git/config` and the parent folder accepted) | Medium | Fixed: strict root rule; hidden components rejected; parent folder rejected; tested |
| 5 | In-repo symlink to `.git/config` was read | Medium | Fixed: symlink targets in ignored or hidden folders excluded; tested |
| 6 | `write_atomic` left temp files on failure and created `0600` files | Medium | Fixed: temp cleanup on `BaseException` tested by forced failure; mode preserved or set from umask (mode not asserted by a test) |
| 7 | `--refresh` overwrote a foreign checkpoint when kit markdown existed | Medium | Fixed: foreign JSON always refused; tested |
| 8 | File that became binary kept `Fully Analyzed` | Low | Fixed; tested |
| 9 | Symlink into the output folder was listed | Low | Fixed; tested |
| 10 | Overclaims in the earlier version of this report | Medium | Corrected |
| 11 | Manual registry kept `Fully Analyzed` after a content change, so the next run hid the drift | High | Fixed by `seen_sha256` acknowledgment; tested by `test_ac4_manual_registry_drift_is_not_hidden_on_next_run` |
| 12 | Saved source check raised `ValueError` when the repo's parent is `/` | Medium | Fixed; tested by `test_ac3_root_parent_saved_source_does_not_crash` |
| 13 | `Opened` rows did not count as pending for the `docs/unified/` gate | Medium | Fixed; tested by `test_ac4_opened_row_counts_as_pending_for_unified_gate` |
| 14 | Unreadable registry or `.md` file produced a traceback | Low | Fixed with `read_or_fail`; `[NOT RUN]` no test |
| 15 | `--refresh` over an unreadable checkpoint could keep a mode with no owner access | Low | Fixed: owner read/write always kept; `[NOT RUN]` no test |
| 16 | Audit file carried a `deep-analysis:generated` marker though a person wrote it | Low | Marker removed |
| 17 | Manual registry `Requires Further Investigation` did not acknowledge the current hash (branch was unreachable) | Medium | Fixed: status removed from `PRESERVED_STATUSES`; tested by `test_ac4_manual_requires_investigation_row_acknowledges_current_content` |
| 18 | Removed files and excluded rows could leave a stale hash, so restored or new text files were flagged wrongly | Medium | Fixed: removed files keep their acknowledged hash; tested by `test_ac4_removed_then_restored_file_is_discovered_not_excluded` (removal and restore) and `test_ac4_excluded_row_restored_as_text_is_discovered_not_requires_investigation` (binary and text) |
| 24 | Output path that is an existing file crashed with a traceback | Low | Fixed: refused cleanly; tested by `test_ac3_output_path_that_is_a_file_is_refused_cleanly` |
| 25 | Manual registry `Requires Further Investigation` had no documented way out; `SKILL.md` lacked the sequence | Medium | Fixed in `SKILL.md` Phase 3 step 6 and the `--refresh` bullet; `[NOT RUN]` no test for the documentation |
| 26 | `SKILL.md` offered syncing `.checkpoint.json` by hand, which does not acknowledge hashes | Low | Fixed: option removed |
| 22 | Round-4 fix removed `Excluded With Reason` from preserved statuses, so an agent's own exclusion was reset to `Discovered` on every run (regression, found by round-5 review) | High | Fixed: an exclusion stays while the content hash is unchanged and the row was not a removed file; tested by `test_ac4_agent_exclusion_survives_unchanged_reruns` |
| 23 | `SKILL.md` did not say how to clear `Requires Further Investigation` or when to re-read before an analyzed status | Medium | Fixed: Phase 3 step 6 now says so; `[NOT RUN]` no test (instructions only) |
| 19 | A file with an exclusion reason could keep an analyzed status | Low | Fixed: any excluded file is `Excluded With Reason`; covered by `test_ac4_file_that_became_binary_is_excluded_not_fully_analyzed` |
| 20 | Saved source path was compared before resolution | Low | Fixed: resolved first; `[NOT RUN]` no direct test |
| 21 | A directory at an output name was discovered after `source-inventory.md` was written | Low | Fixed: refused before any write; tested by `test_ac3_non_file_at_output_name_is_refused_before_writing` |

## 6. Known Limitations

- `[VERIFIED]` If the registry is restored from an older copy (for example a git checkout or a stale editor buffer), an earlier `Fully Analyzed` row is accepted again for content that matches the acknowledged hash. The tool cannot detect that the registry was restored. Do not restore the registry from an older copy after analysis.

- `[NOT RUN]` Windows runtime: `inventory.py` and `installer/*.ps1` were not executed on Windows; `pwsh` is not installed here.
- `[NOT RUN]` Real process interruption during a batch. The resume test runs the tool again after a completed run; it does not kill a process mid-write.
- `[NOT RUN]` Permission of an existing `0600` file after a rewrite is preserved by code but not asserted by a test.
- `[VERIFIED]` The script does not connect to a database. Live-DB objects stay `[UNKNOWN]` or `[NEEDS INVESTIGATION]`.
- `[VERIFIED]` Phases 2, 3.2–3.5, and 4–9 (reading documents, symbol tables, cross-validation, conflict tracking, `docs/unified/`, `coverage-report.md`, `final-audit.md`) depend on the agent following `SKILL.md` and `reference.md`. Static tests cannot verify them.
- `[VERIFIED]` Hidden directories not on the allowlist (`.github`, `.cursor`, `.circleci`, `.devcontainer`, `.husky`) are skipped entirely, so files under them are not inventoried.
- `[VERIFIED]` A saved doc source is accepted on re-run if it is a non-hidden path under the repo, or under the repo's parent folder (not the parent itself, and not when the parent is the filesystem root). This is broader than the `--include-siblings` rule, which only lists sibling folders. Secret rules still apply to every file inside it, but a non-secret-named file under the parent is read.

## 7. Final Release Decision

**NOT READY (pending a successful independent review of the current state).** The round-4 review (0 critical, 0 high, 3 medium, 3 low) raised findings 17–21 above; each is fixed and checked by the tests in §5, except where a row says `[NOT RUN]`. A review of the final state has not been run yet. Commit and push need explicit approval. The Windows, real-interruption, and unreadable-file gaps in §6 stay as documented limitations.
