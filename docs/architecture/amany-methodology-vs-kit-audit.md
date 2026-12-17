# Amany Methodology vs Plugin Engineering Kit — Deep Capability Audit

<!-- kit:mamdouh-engineering-kit -->

**Status:** Read-only capability audit (no implementation)  
**Date:** 2026-12-08  
**Auditor role:** Principal AI Engineering Architect  
**Scope:** Explain *why* a single continuous architecture-investigation prompt produced deeper ERP operational understanding in several areas than the current Kit — using evidence from the actual Kit and available inputs.

**Method rule:** A capability is counted only if executable code, tests, or an on-disk agent/skill workflow actually implements it. Instruction text alone is classified as **Mentioned only**.

---

## Evidence availability (critical)

| Input claimed | Status in this audit | Path / note |
| --- | --- | --- |
| Amany’s original investigation prompt | **FOUND (high confidence)** | `/Users/moelshaer/Desktop/Cursor_Project_Intelligence_Prompt.pdf` — “Ultimate Cursor Project Intelligence Prompt” (7 pages). Referenced as kit seed in [Project Intelligence kit build](90602cdd-fc2b-441d-a1d9-c1ea961b3f30) (2026-12-06). Extracted text used for Investigation A. |
| Plugin Engineering Kit repo | **FOUND** | `/Users/moelshaer/skills` |
| PI / DPI architecture | **FOUND** | `skills/global/project-intelligence/`, `skills/global/deep-project-intelligence/` |
| V2 design + I1 + I2 | **FOUND** | `docs/architecture/project-intelligence-v2-*.md`; `project_state.py`; tests |
| Comparison results: Amany docs vs `project-context` | **NOT FOUND** | No Amany corpus directory; no `documentation-comparison.md` / side-by-side report under kit or `/Users/moelshaer/Documents/Plugin-erp`. Searches for `*amany*` dirs returned empty. |
| Target ERP for topic existence checks | **PARTIAL** | `/Users/moelshaer/Documents/Plugin-erp` (Hangfire modules exist in Backend). Not used as a full run artifact of either methodology. |

**Hypothesis (labeled):** The PDF is the prompt family Amany used (or a near-identical descendant). The Dec 7 “Deep Project Intelligence & Documentation Reconciliation” prompt in [kit chat](90602cdd-fc2b-441d-a1d9-c1ea961b3f30) is a *different* artifact: it treats “Amany’s existing documentation” as a **corpus to reconcile**, not as Amany’s investigation method.

Because comparison findings are missing, Investigation C cannot cite Amany’s Hangfire/invoice conclusions as verified text. Gaps are explained from **methodology + Kit enforcement evidence**, with ERP file existence only as *opportunity* evidence.

---

## 1. Executive findings

1. **Amany’s advantage is methodological continuity + operation-first tracing, not a secret tool.** The PDF prompt is one continuous Principal-Architect investigation that repeatedly forces UI→API→service→DB/job paths, business workflows, auth lifecycle, and high-risk areas (inventory, balances, transactions) before documentation is considered done.
2. **The Kit’s executable core is inventory/discovery safety and (v2) claim/evidence/freshness state — not operation comprehension.** `discover.py` / `inventory.py` enforce fingerprints, confinement, and registries. Deep tracing of posting/Hangfire/stocktaking is **instruction-only** in DPI/PI skills and adapters.
3. **I1/I2 strengthen trust of *claims*, not discovery of *operations*.** `project_state.py` can store/verify/freshness-check claims once someone forms them; it does not walk execution graphs or enqueue investigations (I3+ designed, not built).
4. **DPI’s “execution-traces.md” and Hangfire adapter tips create a false sense of depth.** Templates and `adapters/aspnet-core.md` *mention* Hangfire; no Python or test asserts a complete sales-posting or auth-pipeline trace.
5. **Phaseization and deliverable pressure likely dilute depth allocation.** Kit workflows optimize for many Markdown artifacts, coverage denominators, and phase gates. Amany’s prompt optimizes for *understanding critical workflows* and explicitly deprioritizes minor utilities.
6. **Without the comparison corpus, specific “Amany found X, Kit missed X” claims for Hangfire/purchase/stocktaking remain hypotheses.** The structural reasons those topics are *easy to miss under Kit runs* are evidenced below.
7. **The winning architecture is not “more agents/phases.”** It is: continuous operation-centric investigation sessions + durable claim/evidence/freshness (I1/I2) + supervised gaps + blind comprehension scoring — with documentation as a projection, not the goal.

---

## 2. Investigation A — Reconstruct Amany’s methodology

### 2.1 Source used

Primary: extracted text of `/Users/moelshaer/Desktop/Cursor_Project_Intelligence_Prompt.pdf` (“ULTIMATE CURSOR PROJECT INTELLIGENCE PROMPT”).

### 2.2 Explicit investigation sequence (required by prompt)

| Phase | Explicit requirement |
| --- | --- |
| 1 Discovery | Systematic repo inspection; **inspect actual implementation, not filenames**; follow UI→API→logic→DB; module dependencies; incremental checklist if large |
| 2 Business domain | Problem, users, entities, workflows, rules, roles, tenant/branch, lifecycles, exceptions, financial/transactional rules; per-module purpose/deps/failures; **do not invent**; mark UNKNOWN / NEEDS INVESTIGATION |
| 3 Architecture RE | Layers, DI, request lifecycle, **authz lifecycle**, error handling, caching, offline, concurrency, transactions; inconsistencies/debt — **no refactor** |
| 4 Database intelligence | Tables/PK/FK/indexes/constraints/views/SPs/triggers/transactions/tenancy; for important ops: **UI → API → Service → Repository → SQL/SP → Result → UI**; distinguish verified vs inferred if live DB unavailable |
| 5 Business flow mapping | E2E workflows: entry, UI path, API, backend, validations, DB, transactions, response, errors, **side effects**, related modules; Mermaid; **prioritize critical workflows over minor utilities** |
| 6 Conventions | From existing code only |
| 7 Risk & change impact | Sensitive areas; **financial calculations, transactions, auth, multi-tenancy, deletion, inventory and balances**, integrations, offline, compatibility |
| 8 Permanent project context | `docs/project-context/*` + optional `.cursor/rules` |
| 9 Cursor rules | Concise; deep knowledge in docs |
| 10 Maintenance protocol | Future agents must re-read, re-trace, update |
| 11 Verification | Re-check against source; evidence labels VERIFIED/INFERRED/UNKNOWN/NEEDS INVESTIGATION; no fabrication |

Follow-ups: pre-task investigation, post-task doc sync, context recovery.

### 2.3 Cross-layer reasoning (explicit)

- Repeated full-stack path formula (Phases 1, 4, 5).
- Module dependency identification (Phase 1).
- Side effects and related modules on every workflow (Phase 5).
- Risk map linking code modules to DB objects (Phase 7).

### 2.4 Execution-path encouragement (explicit)

- “Follow important execution paths from UI to API to business logic to database and back.”
- Dedicated DB path template with Result→UI.
- “Open” semantics implied by inspect-actual-implementation; unfinished if unexplored.

### 2.5 Business-operation discovery (explicit)

- Phase 2 + Phase 5 are first-class, not appendices.
- Critical workflows prioritized over utilities.
- Financial/transactional rules and inventory/balances called out as risk foci.

### 2.6 FE / BE / DB / jobs connection (explicit)

- Jobs/queues/events/scheduled tasks in Phase 1 explore list.
- Workflows must record side effects (natural home for Hangfire enqueue vs in-request posting).
- Auth lifecycle in architecture phase (order of middleware/handlers).

### 2.7 Unknowns / incompleteness (explicit)

- Labels: VERIFIED / INFERRED / UNKNOWN / NEEDS INVESTIGATION.
- Never claim complete understanding while important areas remain unexplored.
- Checklist continuity for large repos.
- Verification phase before “done.”

### 2.8 Why one continuous investigation preserves context better (analysis)

**Verified properties of the prompt:** single ROLE, single mission, phases are sequential sections of one brief, not separate agent products; later phases explicitly consume earlier understanding (flows use architecture+DB; risk uses flows).

**Hypothesis:** In one Cursor Agent session, intermediate discoveries (e.g., “sales post enqueues Hangfire job X”) remain in context for later DB/side-effect questions. Kit default practice splits work across PI scanner → many project-context files → optional DPI 0–11 → optional v2 state, often across chats, with Markdown as the handoff. Handoff loses working memory unless every intermediate fact was written down — and Kit incentives favor finishing templates over finishing one posting path.

### 2.9 Explicit prompt vs demonstrated Amany outcomes

| | |
| --- | --- |
| **Explicitly required** | Continuous reverse-engineering; E2E flows; DB path tracing; risk focus on inventory/balances/auth/transactions; evidence labels; project-context docs |
| **Demonstrably achieved by Amany** | **Cannot verify in this workspace** — Amany’s ~50-file corpus is not present. User asserts deeper ERP understanding in several areas; treat as **user-reported**, not independently re-scored here |
| **Must not conflate** | DPI reconciliation prompt (reads Amany docs *as input*) ≠ Amany’s investigation method |

---

## 3. Investigation B — Actual Kit capability matrix

Classification key:

- **Code** = enforced by Python / tests / scripts  
- **Workflow** = agent/skill/workflow that operators are expected to run (instruction-driven process with named phases/tools)  
- **Mentioned** = appears in skill/reference/adapter text only  
- **Missing** = not present in shipped Kit for this concern  

| Capability (from Amany methodology) | Kit classification | Evidence |
| --- | --- | --- |
| Systematic file inventory + fingerprints | **Code** | `skills/global/deep-project-intelligence/inventory.py`; `skills/global/project-intelligence/discover.py`; tests `test_deep_inventory.py`, `test_discover.py` |
| Path confinement / secrets skip / no app mutation by scanners | **Code** | Same scripts + safety tests |
| Fast `docs/project-context/` scaffold | **Code** + **Workflow** | `discover.py` writes stubs; PI `SKILL.md` instructs Behavior fill |
| Force open route/handler bodies before Behavior done | **Workflow** / **Mentioned** | PI `SKILL.md` lines 38–45 (strong instructions); **no Python asserts** bodies were opened |
| UI→API→DB execution tracing | **Mentioned** / **Workflow** | DPI `SKILL.md` Phase 5–ish runtime; `reference.md` §3.4 `execution-traces.md` template; **no code generates/validates traces** |
| Hangfire / background job tracing | **Mentioned** | `adapters/aspnet-core.md` lines 17–20 (“Hangfire/Quartz if present”); jobs-catalog in reference §; **no job graph engine** |
| Auth middleware order reconstruction | **Mentioned** / **Workflow** | DPI Phase 3 + adapter middleware section; **no pipeline parser** |
| Business operation prioritization (critical over utilities) | **Mentioned** | PDF had it; Kit DPI emphasizes **full file coverage** gates (`Fully Analyzed`) which can invert priority |
| Atomic knowledge catalog from legacy docs | **Workflow** | DPI Phase 1 instructions; template in `reference.md` §3.3 |
| Claim / evidence JSON authority | **Code** (I1/I2) | `project_state.py` `add-claim`, `add-evidence`, projection; `tests/test_project_state.py` |
| Live-hash freshness + scoped stale | **Code** (I2) | `check_freshness`; `tests/test_project_state_i2.py` |
| Independent verification records + pack isolation gates | **Code** + **Workflow** | `record_verification`, `write_verifier_pack`, `roles/verification.md`; isolation still best-effort for agents (I2 completion report) |
| Supervised investigation queue / approvals | **Missing** (designed I3) | Design doc only; no `investigations.json` writers in I1/I2 |
| Gap engine / scenario comprehension harness | **Missing** (I4/I6) | Design only |
| Blind Amany benchmark engine | **Missing** (I5) | Design only; corpus path gated |
| Automatic cross-module dependency graph for business ops | **Missing** | Mentions in skills; discover stubs “not invented” |
| Measurable operation comprehension vs code (hidden Qs) | **Mentioned** / partial **Workflow** | PI comprehension self-test in `reference.md` §3 — agent-run, not sealed harness |
| Continuous single-session operation investigation “mode” | **Missing** as product | Closest: paste PDF / run DPI; Kit default is multi-artifact phased docs |

### 3.1 What I1/I2 actually add (verified)

From `project_state.py` and I2 completion report:

- Durable claims/evidence/deps/fingerprints/verifications under `docs/deep-analysis/state/`.
- Evidence fingerprints; freshness vs rejection separation; VER history append-only.
- **Do not** implement end-to-end operation tracing (explicit I2 out-of-scope).

### 3.2 What scanners actually do (verified)

`discover.py` creates `business-workflows.md` with placeholder text telling the agent to trace later — it does **not** trace (`discover.py` ~643–652).  
`inventory.py` classifies files and hashes; it does **not** interpret Hangfire jobs or posting semantics.

---

## 4. Evidence-backed gap analysis (Investigation C)

### 4.1 Comparison corpus status

**Verified:** No on-disk Amany-vs-project-context comparison report was available to this audit.  
Therefore topic-level “Amany said … Kit said …” pairs are **not verified**.

### 4.2 Topic opportunity evidence in Plugin ERP (not methodology outcomes)

These paths show the ERP *contains* the surfaces the user named — so a methodology that fails to prioritize them will miss operational truth:

| Topic | Opportunity evidence (ERP tree) | Kit enforcement of deep answer |
| --- | --- | --- |
| Sales invoice posting + Hangfire | e.g. `Backend/Framework/Plugin.Framework.Api/Startup/HangfireModule.cs`, `…/Jobs/HangfireJobScheduler.cs`, Sales features under `Plugin.Modules.Sales/` | **Mentioned** (adapter); not code-enforced |
| Purchase posting in-request | Purchase module tree `Plugin.Modules.Purchase/` exists | No dedicated purchase-posting tracer |
| Inventory / balance calculations | Inventory DB projects + Item balance patterns in Sales deletion/performance chats | Risk called out in PDF Phase 7; Kit PI/DPI mention balances in skills/rules but no calculator tracer |
| Stocktaking | Present as product concern (Azure DevOps notes in agent store; modules likely under Inventory) | No stocktaking-specific skill |
| Authentication execution order | `Program.cs` / middleware under `Plugin.Framework.Api` | Adapter asks for middleware order; no automated pipeline extract |
| Cross-module deps / DB side effects / error recovery | Scattered across modules | Trace template asks for them; completeness not tested |

### 4.3 Root causes of missed findings (evidence → cause)

| Root cause | Evidence | Effect on topics above |
| --- | --- | --- |
| **R1. Documentation deliverable gravity** | PI/DPI “Done when” lists many Markdown files; discover stubs workflows | Agents spend budget filling catalogs; Hangfire enqueue vs sync post may never be finished |
| **R2. File-coverage metric ≠ operation coverage** | DPI coverage dimensions emphasize files/symbols/`Fully Analyzed` | Can mark Sales C# files analyzed without tracing post→Hangfire→SP→ItemStores |
| **R3. No executable execution-trace validator** | `execution-traces.md` is a Markdown template (`reference.md` §3.4); tests do not parse traces | Incomplete posting traces still “pass” kit validation |
| **R4. Context discontinuity** | Separate PI then DPI then optional v2; multi-chat handoff via Markdown | Cross-layer insights (auth order affecting posting) drop unless written |
| **R5. Critical-path priority inverted** | Amany PDF: prioritize critical workflows; Kit default full inventory | Stocktaking/purchase edge paths lose to scanning thousands of files |
| **R6. Jobs treated as catalog, not as posting semantics** | jobs-catalog / Hangfire tip in adapter | “Job exists” ≠ “invoice post is async via Hangfire with these side effects” |
| **R7. I1/I2 arrive after discovery** | I2 closed; tracing deferred | Even perfect freshness cannot recover operations never claimed |
| **R8. Comparison/benchmark unused** | Amany corpus not in kit; I5 not built | Kit cannot systematically learn where it under-traces relative to Amany |

### 4.4 Hypotheses for specific user-named gaps (labeled)

| Topic | Hypothesis (not verified Amany text) |
| --- | --- |
| Sales posting + Hangfire | Continuous Phase 5 side-effect requirement surfaces enqueue vs in-process post; Kit file analysis of Sales handlers may stop at service call without opening Hangfire scheduler/job body |
| Purchase posting inside request | Contrastive workflow mapping (sales async vs purchase sync) needs same-session comparison; Kit phases may document modules separately |
| Inventory/balance/stocktaking | PDF Phase 7 forces risk focus; Kit has business-logic-auditor skill for *changes*, not for baseline operation mapping in PI/DPI core path |
| Auth execution order | Architecture phase in PDF is lifecycle-centric; Kit middleware registry is instruction-only and easy to stub |
| DB side effects / error recovery | Trace template fields exist; without forcing unresolved segments to block *operation* completion (vs file completion), recovery paths stay thin |

---

## 5. Investigation D — Recommended target architecture

**Goal:** Understand unfamiliar ERP business operations accurately. Docs are projections.

### 5.1 Design principles

1. **Operation-first sessions** — one continuous investigation per critical business operation (or tightly related family), using Amany PDF Phases 1–5/7 as the *session brief*, not 12 documentation phases as the scoreboard.
2. **Claims as memory** — every durable finding becomes a claim+evidence (I1/I2) with `layer` tags (frontend/backend/database/job/integration).
3. **Freshness + independent VER** — already built; apply to operation claims.
4. **Supervised gaps** — when a trace hits unresolved segment, create INV (I3 design) instead of writing prose UNKNOWN and moving on.
5. **Comprehension over coverage** — score hidden operation questions; file `% Fully Analyzed` is supporting, not primary.
6. **Fewer permanent agents** — one orchestrator + role briefs; no explosion of agents/phases.

### 5.2 Proposed loop (conceptual — not implemented)

```text
Select critical operation O (user or heuristic)
  → Continuous Amany-style trace session (FE→BE→DB→jobs→errors)
  → Emit claims/evidence/deps via project_state.py
  → check-freshness on dependent paths
  → write-verifier-pack + independent VER
  → If gaps: supervised INV (future) else project Markdown views
  → Blind comprehension Qs for O (future harness)
```

Reuse: `discover.py`/`inventory.py` for denominators and drift; I1/I2 for trust; DPI adapters as *hints* inside the operation session; PI project-context as optional projection.

**Anti-pattern to avoid:** Adding more Markdown phases without an operation completion predicate.

### 5.3 Operation completion predicate (proposed)

An operation is “understood enough” only when:

- End-to-end call chain recorded with file:symbol evidence  
- Sync vs async/job boundary explicit  
- DB writes/SPs named or explicitly UNKNOWN after search  
- Authz/tenancy checks on the path named or absent-with-search  
- Error/rollback path at least partially traced  
- Claims registered and independently VER’d or marked unverified with reasons  

This is stricter than “all files Fully Analyzed.”

---

## 6. Investigation E — Controlled experiment design

### 6.1 Fairness controls

| Control | Specification |
| --- | --- |
| Repo snapshot | Fixed git commit of Plugin ERP (Backend+Frontend+DB scripts); record SHA |
| Model | Same model/tier for both arms |
| Time budget | Same wall-clock / same max tool calls |
| Questions | Same sealed set of business-operation questions (posting, Hangfire, purchase, balances, stocktaking, auth order, cross-module, errors) |
| Tools | Same Cursor Agent tool access; no production DB unless both arms get it |
| Evaluation | Third party or sealed rubric; answers scored against code evidence, not against Amany prose |

### 6.2 Arms

1. **Amany-method arm:** Paste Ultimate PI PDF master prompt; forbid reading Amany’s prior docs and Kit `docs/project-context` / `docs/unified` if present.  
2. **Kit arm:** Run installed PI then DPI per SKILL.md (or Kit-default workflow only); forbid Amany corpus.  
3. **Optional hybrid arm (later):** Operation-first session + I1/I2 claim write (still no Amany corpus).

### 6.3 Anti-leakage (Amany answers must not contaminate Kit discovery)

- **Physical isolation:** Amany corpus and any comparison notes offline / outside workspace for Kit arm.  
- **Sealed answer key:** Evaluator holds hidden expected evidence paths; not in agent context.  
- **Blind discovery store:** Kit writes only to a fresh `docs/deep-analysis/state/` and temp docs dir; no ingest of Amany markdown.  
- **Prompt scrubbing:** Kit arm system prompt must not quote Amany findings.  
- **Fresh chats:** No shared transcript.  
- **Hash gate:** Pre-flight fail if workspace contains filenames matching Amany export patterns.  
- **Post-hoc leakage audit:** Diff agent-opened files; fail if Amany paths were read.

### 6.4 Scoring

- Evidence-based: each answer cites paths; grader opens paths.  
- Partial credit for INFERRED with correct uncertainty.  
- Zero for plausible but wrong Hangfire/sync claims.  
- Separate metrics: operation accuracy, evidence quality, hallucination rate, time-to-first-correct-critical-path.

### 6.5 Success criterion for Kit evolution

Hybrid arm ≥ Amany arm on operation accuracy **without** reading Amany docs, while retaining I2 freshness/verification properties.

---

## 7. Prioritized recommendations

| Priority | Recommendation | Rationale |
| --- | --- | --- |
| P0 | Treat Ultimate PI PDF Phases 1–5/7 as the **operation investigation brief**; stop scoring success by template file count alone | Matches Amany’s winning behavior |
| P0 | Require claim+evidence registration (I1/I2) for every critical-path finding | Durable memory across chats |
| P1 | Define operation completion predicate + unresolved-segment blocking | Fixes false completion |
| P1 | Run controlled experiment (§6) before more phases | Evidence over intuition |
| P2 | When building I3, enqueue from failed/incomplete operation traces, not from missing Markdown sections | Aligns supervised work with ops |
| P2 | Keep Hangfire/auth/balance as first-class risk checklist items inside operation brief (already in PDF Phase 7) | Prevents known miss classes |
| P3 | Benchmark vs Amany only with sealed corpus + blind protocol (I5 design) | Avoid leakage |
| P3 | Avoid adding permanent agents or extra documentation phases | User constraint + diminishing returns |

**Do not (this audit):** implement I3–I8, new skills/agents, or architecture code.

---

## 8. Risks and unresolved questions

| Item | Type |
| --- | --- |
| Amany corpus and comparison report missing — topic-level superiority not re-verified | **Unresolved / blocker for empirical claims** |
| Confirm whether Amany used the Desktop PDF verbatim or a variant | **Unresolved** |
| Whether Kit DPI runs on Plugin-erp ever produced `execution-traces.md` for sales posting | **Unresolved** (no deep-analysis tree found under Plugin-erp) |
| Model/tooling differences in Amany’s original run vs Kit runs | **Unresolved confounder** |
| Live DB access asymmetry | **Risk** to fairness of any experiment |
| Over-correcting into endless tracing without ship criteria | **Risk** — mitigate with operation predicate + time box |
| I2 isolation still best-effort for agents | **Known limitation** (I2 completion report) |

---

## 9. Conclusions

**Why Amany likely went deeper:** one continuous, operation- and side-effect-centric investigation prompt that forces full-stack paths and prioritizes critical workflows — preserving cross-layer context until posting/Hangfire/auth/balance questions are answered.

**Why the Kit misses those findings despite sophisticated machinery:** its *enforced* strengths are scanning safety and (now) claim freshness/verification; its *depth* for ERP operations lives mostly in agent instructions and Markdown templates that do not block completion when execution traces are thin. Multi-phase documentation workflows further fragment context and invert priority toward file coverage.

**What to build next (direction only):** operation-first continuous sessions writing into I1/I2 state, supervised gaps, and sealed comprehension experiments — not more documentation generators.

---

## Appendix A — Key path index

| Artifact | Path |
| --- | --- |
| Amany-method prompt PDF | `/Users/moelshaer/Desktop/Cursor_Project_Intelligence_Prompt.pdf` |
| PI skill | `skills/global/project-intelligence/SKILL.md` |
| DPI skill | `skills/global/deep-project-intelligence/SKILL.md` |
| Execution trace template | `skills/global/deep-project-intelligence/reference.md` §3.4 |
| ASP.NET adapter (Hangfire mention) | `skills/global/deep-project-intelligence/adapters/aspnet-core.md` |
| I1/I2 engine | `skills/global/deep-project-intelligence/project_state.py` |
| I2 closure | `docs/architecture/project-intelligence-v2-i2-completion.md` |
| V2 design | `docs/architecture/project-intelligence-v2-design.md` |
| ERP Hangfire (opportunity) | `Documents/Plugin-erp/Backend/Framework/Plugin.Framework.Api/Startup/HangfireModule.cs` |

## Appendix B — Classification summary counts

Approximate matrix tally for Amany-derived capabilities in §3: **Code ~6**, **Workflow ~5**, **Mentioned ~8**, **Missing ~6** (overlapping categories; illustrative of skew toward instructions over enforcement for operational understanding).
