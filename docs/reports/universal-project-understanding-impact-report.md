# Universal Project Understanding — Complete Change Impact & Understanding Report

<!-- kit:mamdouh-engineering-kit -->

**Status:** Implementation complete for Approach A (prompt/methodology upgrade).  
**Baseline commit compared:** `134bf69` (team-grade docs bar on `main`).  
**Working tree:** uncommitted upgrade described here (not pushed at report time).  
**Verification in this session:** `./scripts/validate-kit.sh` exit 0; `python3 -m unittest tests.test_discover tests.test_installer tests.test_pre_push tests.test_deep_inventory tests.test_team_grade_docs tests.test_universal_understanding` → `Ran 59 tests` · `OK (skipped=1)`. Independent re-review: 0 Critical / 0 High.

**Labels used below:** `[IMPLEMENTED]` shipped instructions/artifacts · `[TESTED]` covered by automated contract tests · `[PRESERVED]` unchanged behavioral surface · `[INFERRED]` expected agent behavior when following the skill · `[UNVERIFIED]` not demonstrated on a live customer repository in this session · `[NOT SOLVED]` explicitly out of scope for Approach A.

---

## 1. Executive summary

The kit’s deep scan path (`/deep-project-intelligence`) was upgraded from a **nine-phase documentation-reconciliation workflow** into a **twelve-phase (0–11) universal project understanding engine**. Discovery remains deterministic (`inventory.py`, `discover.py` — **zero diff**). Analysis depth, middleware/runtime/business gates, evidence schema, multi-dimension coverage, framework adapters, and an independent auditor that may **reopen and downgrade** false completions are now explicit in agent instructions (`SKILL.md`, `reference.md` §§10–17, `adapters/`).

**Practical meaning:** when an agent follows the skill on a real repo, it is instructed to classify the project without forcing ERP/web, reconstruct lifecycle and middleware **scope** (not “file exists ⇒ global”), refuse Phase 10 docs while untraced entry points or unfinished statuses remain, and finish with a second-pass auditor plus a measured comprehension score — never a claim of 100% understanding.

This report explains before/after, components, scenarios, quality, tests, compatibility, limitations, and an owner walkthrough. It does **not** invent runtime performance gains or claim adapters are “fully supported” beyond being investigation checklists.

---

## 2. Why this upgrade was needed

### What existed before (`134bf69`)

| Capability | State |
| --- | --- |
| Fast index | `/project-intelligence` + `discover.py` → `docs/project-context/` + team-grade extras |
| Deep path | `/deep-project-intelligence` + `inventory.py` → Phases 1–9 skewed to inventory → doc reading → broad codebase batch → reconcile → unified docs → coverage → self-audit |
| Safety | SHA checkpoints, secrets/symlink/path refusal, manual markers, fail-closed foreign checkpoints |
| Team-grade | Module sections, glossary, history, onboarding, comprehension test |

### What was missing or insufficient

1. **No mandatory project-profile / universal classification** — manifests were listed; architecture style and domain were easy to invent from folder names.  
2. **Middleware/bootstrap mentioned, not gated** — a class named `AuthMiddleware` could be treated as global without registration/order/scope evidence.  
3. **Runtime traces optional in practice** — `execution-traces.md` existed; untraced entry points did not clearly block unified docs.  
4. **Symbol registry flat** — weak call/inject/register/authorize relationships.  
5. **Evidence model thin** — four labels (`VERIFIED`/`INFERRED`/`UNKNOWN`/`NEEDS INVESTIGATION`) without Claim/Evidence/Confidence or `Potential Gap` / gated `Missing / Not Implemented`.  
6. **Coverage ~10 metrics** — easy to hide a weak middleware or security dimension behind a strong file %.  
7. **No framework adapters** — stack-neutral prose only.  
8. **Phase 9 audited its own Phase 7–8 output** — no reopen/downgrade independent pass.  
9. **Premature completion risk** — `Fully Analyzed` was file-local; Phase 7 could unlock while routes/middleware stayed untraced.

---

## 3. Before vs. after comparison

| Area | Before | After | Verified how |
| --- | --- | --- | --- |
| Phase model | Step 0 + Phases 1–9 | Phases **0–11** | `SKILL.md` headings; `test_ac1_skill_has_phases_0_to_11…` |
| Classification | Implicit | `project-profile.md` + adapter selection | Skill Phase 1; `reference.md` §16–§17 |
| Middleware | Bullet in old Phase 3 | Phase 3 + §12 (15 questions) + `middleware-registry.md` | Contract headings/tests |
| Runtime | Traces file | Phase 5 + §13; untraced entries block Phase 10 | Skill text + §13 |
| Evidence | 4 tags | §10 claim schema + statuses | `test_ac2_…` |
| Coverage | ~10 metrics | §11 multi-dimension table; no single misleading % | Reference + skill Phase 11 |
| Adapters | None | 10 adapters + README | `test_ac3_adapters_exist…` |
| Auditor | Self-checklist | §15 reopen/downgrade | Skill Phase 11; final-audit checklist |
| PI vs DPI | Parallel depth unclear | PI points to DPI for deep understanding | PI `SKILL.md` |
| `inventory.py` / `discover.py` | Hardened scanners | **Unchanged** | `git diff --quiet`; `test_inventory_and_discover_have_no_working_tree_diff` |
| Manual recovery | In old Phase 3 step 6 | Restored in `reference.md` §1.1 | `test_manual_registry_recovery…` |

**Phase map** (`reference.md` §1.2): old Step 0→0; old 1–2→0–1; old 3→2–8; old 4–6→9; old 7→10; old 8–9→11.

---

## 4. Detailed explanation of every major change

### 4.1 Universal project classification & project profile

1. **Previous:** discovery listed manifests/files; no required profile artifact.  
2. **Limitation:** agents forced ERP/web labels.  
3. **New:** Phase 1 writes `docs/deep-analysis/project-profile.md` (type, domain if evidenced, languages, frameworks, runtimes, package managers, build, deploy, DBs, services, FE/BE, architecture style). Prefer `Unknown` / `Not Applicable`.  
4. **Mechanism:** agent instruction + §16 template; selection table §17.  
5. **Impact:** first artifact answers “what is this repo?” before deep prose.  
6. **Does not solve:** automatic ML classification; wrong labels if agent ignores Prefer-Unknown.  
7. **Verified:** skill/reference contract tests; `[UNVERIFIED]` on live repos.

### 4.2 Architecture reconstruction

1. **Previous:** structure mixed into one Phase 3 “Repository & Structure” bullet.  
2. **Limitation:** folder-name architecture.  
3. **New:** Phase 2 requires imports, DI, calls, config, execution paths.  
4. **Mechanism:** orchestration in `SKILL.md`; evidence statuses §10.  
5. **Impact:** boundaries and dependency direction must cite evidence.  
6. **Does not solve:** automated cycle detection tooling.  
7. **Verified:** instruction presence `[IMPLEMENTED]`/`[TESTED]` phrasing; behavioral architecture quality `[INFERRED]`/`[UNVERIFIED]`.

### 4.3 Bootstrap & application lifecycle

1. **Previous:** “Infrastructure & Runtime” bullet.  
2. **Limitation:** startup order undocumented.  
3. **New:** Phase 3 → `application-lifecycle.md`; adapters list Host/`main`/lifespan starting points.  
4. **Mechanism:** adapter prompts + Phase 3.  
5. **Impact:** ordered init/shutdown when evidence exists.  
6. **Does not solve:** observing live process startup without authorization.  
7. **Verified:** adapter section contract; live lifecycle accuracy `[UNVERIFIED]`.

### 4.4 Middleware registration, order, scope, execution

1. **Previous:** middleware listed among backend concerns.  
2. **Limitation:** existence ≠ global application.  
3. **New:** `middleware-registry.md` + §12 fifteen questions (define, register, order, scope, conditions, short-circuit, failure, routes, bypasses, tests).  
4. **Mechanism:** Phase 3 + auditor hunt for unanalyzed middleware (§15).  
5. **Impact:** route-scoped vs global must be traced.  
6. **Does not solve:** dynamic runtime registration without code evidence.  
7. **Verified:** ≥15 numbered questions in §12 (`test_ac2_…`).

### 4.5 Symbol relationships & dependency tracing

1. **Previous:** symbol table with limited kinds.  
2. **Limitation:** opened ≠ related.  
3. **New:** Phase 4 requires edges: calls, implements, extends, imports, injects, registers, publishes, subscribes, reads, writes, validates, authorizes, depends on; kinds extended (interceptor, filter, pipe, provider, factory).  
4. **Mechanism:** `symbol-analysis-registry.md` guidance in `reference.md` §3.2 + Phase 4.  
5. **Impact:** dependency questions become first-class.  
6. **Does not solve:** full automatic call-graph extraction in Python.  
7. **Verified:** reference text; graph completeness `[UNVERIFIED]`.

### 4.6 Runtime execution flows

1. **Previous:** `execution-traces.md` template existed; weak gate.  
2. **Limitation:** docs could proceed with holes.  
3. **New:** Phase 5 + §13 sequence template; untraced in-scope entry points → `unresolved-investigation-register.md` and **block Phase 10**.  
4. **Mechanism:** explicit block in skill Phase 5/10 and §13.  
5. **Impact:** entry points must be traced or listed unresolved.  
6. **Does not solve:** every dynamic dispatch path without evidence.  
7. **Verified:** skill/reference wording; end-to-end agent compliance `[INFERRED]`/`[UNVERIFIED]`.

### 4.7 Database & data relationships

1. **Previous:** Phase 3 database bullet + `database-analysis.md`.  
2. **Limitation:** live schema claimed from scripts.  
3. **New:** Phase 6 keeps script-only honesty; mismatches as `Potential Gap` / `[NEEDS INVESTIGATION]`.  
4. **Mechanism:** Hard Rule + Phase 6 + §10.  
5. **Impact:** clearer honesty about artifact vs live DB.  
6. **Does not solve:** authorized live DB inspection automation.  
7. **Verified:** hard rules/tests for “never claim live DB”; live DB path `[NOT SOLVED]`.

### 4.8 APIs & external integrations

1. **Previous:** integrations in analysis/unified lists.  
2. **Limitation:** failure behavior often omitted.  
3. **New:** Phase 6 requires contracts, auth between services, retries/timeouts, failure behavior; auditor looks for integrations without failure notes.  
4. **Mechanism:** Phase 6 + §15.  
5. **Impact:** operational failure paths become required discussion.  
6. **Does not solve:** probing production endpoints.  
7. **Verified:** instruction/auditor checklist.

### 4.9 Business processes & rules

1. **Previous:** domain language §6 + team-grade module sections; weak process↔code matrix.  
2. **Limitation:** invented requirements; rules without implementation links.  
3. **New:** Phase 7 + §14 business-to-code table; gated `Missing / Not Implemented`.  
4. **Mechanism:** §10 gates + §14 fields.  
5. **Impact:** “rule in docs, missing in code” needs search evidence.  
6. **Does not solve:** creating product requirements from nothing.  
7. **Verified:** §10/§14 presence; quality on real ERP `[UNVERIFIED]`.

### 4.10 Security analysis

1. **Previous:** unified security doc + Phase 3 auth bullets.  
2. **Limitation:** “library present ⇒ secure.”  
3. **New:** Phase 8 distinguishes verified issues, potential risks, needs-investigation; coverage dimension for security.  
4. **Mechanism:** Phase 8 + §11 security row + §15.  
5. **Impact:** security libraries alone are insufficient.  
6. **Does not solve:** penetration testing.  
7. **Verified:** instruction text only for depth claims.

### 4.11 Testing & operations intelligence

1. **Previous:** tests listed; ops in infra bullet.  
2. **Limitation:** test file ≠ behavior covered; ops thin.  
3. **New:** Phase 8 maps tests to behaviors; documents CI/CD, deploy, config **names**, health/workers when present.  
4. **Mechanism:** Phase 8 + §11 testing/ops rows.  
5. **Impact:** “no test found” with search terms remains honest.  
6. **Does not solve:** running the target’s CI.  
7. **Verified:** hard rule forbids install/build for doc writing; ops accuracy `[UNVERIFIED]`.

### 4.12 Evidence & confidence model

1. **Previous:** four evidence labels.  
2. **Limitation:** no claim rows; absence treated as absence of feature.  
3. **New:** §10 Claim / paths / symbols / tests / reasoning / confidence / status; includes `Potential Gap`, `Not Applicable`, gated `Missing / Not Implemented`.  
4. **Mechanism:** `evidence-registry.md` + labels still used.  
5. **Impact:** important conclusions must be structured.  
6. **Does not solve:** forcing every sentence into a registry row (impractical); important claims are the target.  
7. **Verified:** `test_ac2_…` asserts schema headings and key statuses.

### 4.13 Multi-dimensional coverage

1. **Previous:** ~10 metrics including honest completion.  
2. **Limitation:** one strong % hides weak middleware/security.  
3. **New:** §11 table (file, symbol, architecture, runtime, middleware, dependency, DB, API, security, business process/rule, testing, ops, evidence). Opened ≠ analyzed; analyzed symbol ≠ verified flow.  
4. **Mechanism:** Phase 11 coverage-report + final-audit checkbox.  
5. **Impact:** weak dimensions stay visible.  
6. **Does not solve:** auto-computing denominators in `inventory.py` (Approach A: no mega-script).  
7. **Verified:** section + tests; numeric denominators on a sample app `[UNVERIFIED]`.

### 4.14 Framework adapters

1. **Previous:** none.  
2. **Limitation:** same checklist for Nest and Go.  
3. **New:** `adapters/` — `README.md`, `generic.md`, `aspnet-core.md`, `nestjs.md`, `laravel.md`, `django.md`, `fastapi.md`, `spring.md`, `flutter.md`, `react-nextjs.md`, `go.md`. Each: Bootstrap, Middleware/pipeline, Runtime tracing.  
4. **Mechanism:** Phase 1 select → open adapter → still follow code.  
5. **Impact:** better starting questions per stack.  
6. **Does not solve:** “full support” of every framework quirk; adapters are **starting points**, not guarantees.  
7. **Verified:** `test_ac3_…`; correctness of every adapter tip against latest framework docs `[UNVERIFIED]`.

### 4.15 Independent auditor

1. **Previous:** Phase 9 checklist after comprehension; same agent.  
2. **Limitation:** rubber-stamp risk.  
3. **New:** Phase 11 §15 — compare inventory vs registries; false completions; untraced entries; unanalyzed middleware; routes without traces; business without links; bad denominators; contradictions; **may downgrade** `Fully Analyzed` → `Partially Analyzed` / `Requires Further Investigation`.  
4. **Mechanism:** skill Phase 11 + final-audit items.  
5. **Impact:** incomplete work can be reopened before “done.”  
6. **Does not solve:** a separate human or separate model process; still the same session unless the user splits agents.  
7. **Verified:** instruction + checklist; effectiveness `[INFERRED]`/`[UNVERIFIED]`.

### 4.16 Fast PI vs Deep DPI

1. **Previous:** both deep in different ways; overlap unclear.  
2. **New:** `project-intelligence/SKILL.md` states deep understanding uses `deep-project-intelligence` Phases 0–11; PI remains fast `docs/project-context/` index + team-grade set.  
3. **Impact:** clear product split.  
4. **Does not solve:** auto-chaining PI→DPI unless the user/workflow asks.  
5. **Verified:** PI skill string + workflow wiring tests.

### 4.17 Engineering workflows & documentation agent

1. **Previous:** Deep Reconcile Docs cited Step 0–Phase 9 / team-grade §§5–9.  
2. **New:** Phase 0–11, adapters, multi-dimension coverage, auditor artifacts; `documentation-engineer` includes universal deliverables.  
3. **Verified:** `test_ac5_workflows_pi_and_agent_wire_phases`.

### 4.18 Guides & changelog

Updated: `README.md`, `docs/usage.md`, `docs/GUIDE.md`, `kit-guide-ar.html`, `docs/kit-guide-ar.pdf`, `CHANGELOG.md` Unreleased, `docs/specs/universal-project-understanding.md`, `docs/specs/team-grade-docs.md` (Phase 10 AC).  
**Verified:** AC-5 greps in `test_team_grade_docs`; PDF rebuilt this session.

### 4.19 Recovery sequence restore (review fix)

Independent review found High: recovery sequence deleted when rewriting phases.  
**Fix:** `reference.md` §1.1 + skill pointers; asserted by `test_manual_registry_recovery_lives_in_reference_section_1_1`.  
**Preserves:** known manual-registry SHA acknowledgment behavior of `inventory.py` (script unchanged).

---

## 5. Architecture and component interaction

```text
User / engineering-workflows (Deep Reconcile Docs)
        │
        ▼
deep-project-intelligence/SKILL.md  (Phases 0–11 orchestration)
        │
        ├── Phase 0 ──► inventory.py ──► source-inventory, file-analysis-registry, .checkpoint.json
        │                 [PRESERVED deterministic safety]
        ├── Phase 1 ──► project-profile.md + adapters/* selection + knowledge-catalog (if docs)
        ├── Phases 2–8 ─► analysis markdown under docs/deep-analysis/
        │                 (lifecycle, middleware-registry, symbols, traces, DB, business, security/tests/ops)
        ├── Phase 9 ──► reconcile / evidence-registry / unresolved-investigation-register
        ├── Phase 10 ─► docs/unified/ (+ team-grade)  [blocked until statuses + mandatory links clear]
        └── Phase 11 ─► comprehension-test + independent auditor + coverage-report + final-audit
                         (may downgrade statuses → return to earlier phases)

project-intelligence ──► discover.py ──► docs/project-context/  (fast index; points to DPI for depth)
```

**Inputs:** open repository, optional `--doc-source`, optional `--include-siblings`.  
**Outputs:** `docs/deep-analysis/*`, `docs/unified/*` (when complete), links into `docs/project-context/` without overwriting manual markers.  
**Dependencies:** Python 3 stdlib scanners; Cursor agent reasoning; no new packages.

---

## 6. Practical scenarios

> Labels: **[HYPOTHETICAL]** unless marked otherwise. Mechanisms cite real files.

### 6.1 Middleware registered but not on every route — **[HYPOTHETICAL]**

- **Before:** agent might write “AuthMiddleware is global” because the class exists.  
- **After:** §12 Q2–Q4/Q13 require registration site and scope; Nest adapter distinguishes `APP_GUARD` vs method decorators (`adapters/nestjs.md`). Auditor flags middleware without scope analysis (§15).  
- **Does not guarantee:** correct conclusion if the agent skips §12.

### 6.2 Entry point never traced — **[HYPOTHETICAL]**

- Phase 5 / §13: untraced in-scope entries go to `unresolved-investigation-register.md` and **block Phase 10**.  
- Phase 11 auditor re-checks routes without traces.

### 6.3 Discovered function vs verified execution path — **[IMPLEMENTED instruction]**

- Hard Rule: never confuse discovery with verified execution.  
- §11: analyzed symbol ≠ verified flow. Statuses: `Discovered` → `Analyzed` → `Traced` → `Verified`.

### 6.4 Business rule in code, missing from docs — **[HYPOTHETICAL]**

- Phase 9 / older reconcile path: `Discovered in source code` / gap-analysis.  
- §14 links process/rule to symbols/API/UI/tests.  
- Inverse (docs claim missing in code): `Missing / Not Implemented` only if §10’s four gates hold.

### 6.5 Incomplete module marked Fully Analyzed — **[IMPLEMENTED instruction]**

- Definition of `Fully Analyzed` unchanged in strictness (all symbols/deps/side effects/errors/rules with evidence).  
- Phase 10 lists blocking statuses explicitly.  
- Auditor may downgrade (§15).  
- **Not solved:** a dishonest agent ignoring instructions.

### 6.6 Independent auditor finds gaps — **[IMPLEMENTED instruction]**

- Explicit hunt list in §15; reopen/downgrade recorded in `final-audit.md`.  
- Same-session limitation: not a separate process unless the user launches one.

### 6.7 Unsupported framework — **[IMPLEMENTED]**

- Load `adapters/generic.md` (§17). Still run Phases 0–11 with stack-neutral tracing.  
- Adapter file ≠ certified support.

---

## 7. Quality improvements and measurable evidence

| Dimension | Improvement claim | Evidence | Confidence |
| --- | --- | --- | --- |
| Analysis depth | More mandatory investigation dimensions | Phases 2–8, §§12–14 | `[IMPLEMENTED]`; live depth `[UNVERIFIED]` |
| Evidence quality | Structured claims + gated missing | §10 | `[TESTED]` headings |
| Completeness gates | Status + trace/middleware/business blocks | Phase 10 | `[TESTED]` phrase assert |
| False completion risk | Auditor downgrade | §15 | `[IMPLEMENTED]`; efficacy `[UNVERIFIED]` |
| Business understanding | Business-to-code | §14 | `[IMPLEMENTED]` |
| Runtime understanding | Trace template + block | §13 | `[IMPLEMENTED]` |
| Maintainability | Detail in reference/adapters; SKILL 100 lines ≤500 | `wc -l` | `[TESTED]` |
| Extensibility | New adapter = new markdown file | `adapters/` | `[IMPLEMENTED]` |
| Doc usefulness | Adaptive deliverables + team-grade retained | §16 + §§5–9 | `[IMPLEMENTED]` |

**Not claimed:** faster scans, higher accuracy %, or that every real project will reach high comprehension scores.

---

## 8. Tests and verification results

### 8.1 Command and results (this session)

```text
./scripts/validate-kit.sh
→ Validated 24 skills, 25 rules, 9 agents. (exit 0)

python3 -m unittest tests.test_discover tests.test_installer tests.test_pre_push \
  tests.test_deep_inventory tests.test_team_grade_docs tests.test_universal_understanding
→ Ran 59 tests in ~5.8s
→ OK (skipped=1)
```

**Skipped:** Windows `pwsh` installer check when `pwsh` is absent (pre-existing).  
**Independent review:** first pass 0C/1H/4M; after fixes re-review **0C/0H** (agent `2b22d168-8d3c-4bf8-87df-935cba1abfee`).

### 8.2 Test groups

| Group | Type | What it tests | Failure prevented | Not covered |
| --- | --- | --- | --- | --- |
| `tests.test_universal_understanding` | Automated **contract** | Phases 0–11, §10–17, adapters, wiring, §1.1 recovery, `git diff` clean on scanners | Silent phase drop, missing adapters, broken recovery pointer, accidental scanner edits | Agent following instructions on a real app |
| `tests.test_team_grade_docs` | Automated **contract** | Team-grade §§5–9, safety phrases, onboarding names, guides, 12 phases | Regression of team-grade bar after rephase | Comprehension score quality |
| `tests.test_deep_inventory` | Automated **behavioral** (temp repos) | Inventory safety, SHA, resume, secrets, symlinks, manual | Weakening scanner safety | Prompt quality |
| `tests.test_discover` | Behavioral | Discover write/preserve/refresh | PI scanner regressions | DPI phases |
| `tests.test_pre_push` / `test_installer` | Behavioral | Hook/install | Gate/install breaks | Understanding quality |
| Live project scan | **Manual / untested here** | End-to-end understanding | — | Entire class `[UNVERIFIED]` |

### 8.3 Notable new test names

- `test_ac1_skill_has_phases_0_to_11_and_stays_under_500_lines`  
- `test_ac2_reference_defines_evidence_coverage_middleware_auditor`  
- `test_ac3_adapters_exist_with_investigation_sections`  
- `test_ac5_workflows_pi_and_agent_wire_phases`  
- `test_inventory_and_discover_have_no_working_tree_diff`  
- `test_manual_registry_recovery_lives_in_reference_section_1_1`

---

## 9. Compatibility and regression analysis

| Concern | Result | Evidence |
| --- | --- | --- |
| `inventory.py` changed? | **No** | `git diff --quiet HEAD -- …/inventory.py` exit 0 |
| `discover.py` changed? | **No** | same |
| Checkpoint / resume / SHA-256 | **Preserved** | untouched inventory + §1.1 instructions restored |
| Manual documentation markers | **Preserved** | Hard Rules; discover/inventory markers unchanged |
| Secret / path / symlink protections | **Preserved** | `test_deep_inventory` still green |
| Installer / validate-kit | **Pass** | 24 skills, 25 rules, 9 agents |
| Pre-push tests | **Pass** in suite (skipped pwsh) | `OK (skipped=1)` |
| Team-grade deliverables | **Preserved** (timing → Phase 11 after 10) | `test_team_grade_docs` |
| Phase renumbering risk | External notes citing old Phase 7/9 may confuse | Mitigated by §1.2 + CHANGELOG; `docs/deep-analysis/release-audit.md` may still say 1–9 (`[UNVERIFIED]` stale doc) |
| Windows installer execution | **Not run** on Windows machine | skipped pwsh |
| Installed `~/.cursor` copy | **Not updated** until user runs installer | editing kit ≠ installing |

**Regression risk residual:** agents with cached old skill text until Reload/reinstall; humans citing old phase numbers.

---

## 10. Known limitations and remaining gaps

1. Approach A = **methodology**, not a deterministic analysis engine.  
2. No new coverage aggregator script (Approach B deferred).  
3. No parallel skill (Approach C deferred).  
4. Adapter files ≠ certified full framework support.  
5. Independent auditor is procedural, not a separate mandatory subagent harness.  
6. No end-to-end fixture proving auditor downgrades on a fake incomplete registry.  
7. Live DB / production systems still require explicit authorization (unchanged policy).  
8. Comprehension never claims 100% understanding by design.  
9. Stale narrative docs (e.g. older release-audit) may still mention nine phases.  
10. Changes are **uncommitted** relative to `origin/main` until the owner requests commit/push.

---

## 11. What the kit can now do that it could not reliably do before

| Capability | Before | Now (when agent complies) |
| --- | --- | --- |
| Refuse forced ERP/web classification | Weak | Explicit ban + profile |
| Demand middleware scope/order evidence | No | §12 + registry |
| Block unified docs on untraced entries | Unreliable | Phase 5/10 gate |
| Structure important claims | Four tags only | §10 schema |
| Show weak coverage dimensions | Easy to hide | §11 table |
| Start stack-specific investigation | Generic only | `adapters/` |
| Reopen false `Fully Analyzed` | Checklist only | §15 downgrade |
| Clear PI vs DPI roles | Ambiguous | PI points to DPI Phases 0–11 |

---

## 12. Recommended next steps

1. **Owner:** review this report + `docs/specs/universal-project-understanding.md`; request commit/push when ready.  
2. **Install:** re-run kit installer / Reload Window so agents load Phases 0–11 + adapters.  
3. **Pilot:** run `/deep-project-intelligence` on one real multi-project repo; inspect `project-profile.md`, `middleware-registry.md`, `execution-traces.md`, `coverage-report.md`, `final-audit.md`.  
4. **Optional Approach B:** tiny stdlib coverage aggregator if denominators prove unreliable.  
5. **Optional:** behavioral fixture where auditor must downgrade a planted false `Fully Analyzed` row.  
6. **Refresh** stale `docs/deep-analysis/release-audit.md` phase numbers when touching release docs.

---

## 13. What Changed Today — Explained to the Project Owner

Imagine you hand the kit a repository and ask it to understand the project.

**Yesterday’s deep path** started with a reliable file inventory (that part was already excellent), then walked code in large batches and eventually wrote unified docs and a self-check. It was strong at “list everything and reconcile old docs,” but weak at forcing the hard questions: *What kind of system is this? How does it boot? Which middleware actually runs on which route? Was this API path ever traced end-to-end? Can we prove this business rule in code? Who double-checks that we did not declare victory too early?*

**Today’s deep path** still begins with the **same** `inventory.py` safety net — secrets skipped, checkpoints resumed, hashes detecting drift, manual pages preserved. Nothing in that scanner was rewritten for this upgrade.

Then the agent is steered through **twelve phases**:

0. Inventory (machine).  
1. Write a **project profile** and pick a **framework adapter** (or generic) — without forcing “this is an ERP.”  
2. Rebuild architecture from real references, not folder names.  
3. Document **startup order** and a **middleware registry** that answers registration, order, and scope.  
4. Analyze files/symbols and record **relationships** (calls, injects, authorizes, …).  
5. Trace **runtime flows**; anything important left untraced blocks final docs.  
6. Connect data and integrations, honestly labeling script-only DB knowledge.  
7. Rebuild **business** behavior and **business-to-code** links; do not invent requirements.  
8. Cover security, tests-vs-behaviors, and operations.  
9. Reconcile evidence and keep an unresolved register.  
10. Only then write the big documentation set (including the team-grade glossaries and playbooks you already required).  
11. Run the comprehension self-test **and** an **independent auditor** that is allowed to say “this was marked complete incorrectly — reopen it.”

**What you get as an owner:** documentation that is supposed to explain not only what files exist, but how the system starts, executes, decides, stores data, fails, and is tested — with visible gaps instead of a fake 100%. **What you still must remember:** the kit instructs and gates; a careless agent can still skip steps. The new auditor and contracts reduce that risk; they do not make it zero. Reinstall/reload so your Cursor session actually loads the new skill text, then pilot on one real project before you trust it as the team’s source of truth.
