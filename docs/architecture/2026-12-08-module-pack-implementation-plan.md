# Amany Module Pack — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Change DPI’s Architect Documentation Pack so each business module is written as a self-contained five-file pack (README, DOMAIN, API_AND_UI, WORKFLOWS, INTEGRATION), matching Amany’s daily navigability without adding engines or agents.

**Architecture:** Instruction-only update inside existing `deep-project-intelligence`: expand `reference.md` §21.9, ship module-pack templates under `state-templates/module-pack/`, and align `SKILL.md` + operator docs. Investigation spine (`operation_first`) and `docs/deep-analysis/` stay as-is; Module Pack is a readable projection.

**Tech Stack:** Markdown skill/reference templates; kit validation via `./scripts/validate-kit.sh` (`scripts/kit.py validate`).

**Spec:** [`2026-12-08-module-pack-documentation-design.md`](2026-12-08-module-pack-documentation-design.md) (AC-1…AC-8).

## Global Constraints

- Marker `kit:mamdouh-engineering-kit` must remain in skill/template bodies.
- No new Python engines, agents, I3–I8, or I1/I2 contract changes.
- No ERP-hardcoded business facts in the kit; encode honesty/projection rules only. ERP remediation (§4 of design) applies when documenting that product later.
- Do not install into `~/.cursor` as part of this change.
- Run `./scripts/validate-kit.sh` before claiming done.

## File map

| File | Responsibility |
| --- | --- |
| `skills/global/deep-project-intelligence/reference.md` §21.9 | Normative Module Pack tree, self-containment, projection, merge, Sales-gate wording |
| `skills/global/deep-project-intelligence/state-templates/module-pack/*` | Empty structural templates + short must/must-not for each of the five files |
| `skills/global/deep-project-intelligence/SKILL.md` | F–M deliverable points at five-file Modules |
| `skills/global/engineering-workflows/SKILL.md` | Deep Reconcile deliverable mentions Module Pack |
| `docs/GUIDE.md`, `README.md`, `QUICKSTART.md`, `INSTALLATION.md` | Operator one-liner lists five files |
| `docs/architecture/2026-12-08-module-pack-documentation-design.md` | Status → approved |

---

### Task 1: Expand `reference.md` §21.9

**Files:**
- Modify: `skills/global/deep-project-intelligence/reference.md` (section `### 21.9` through end of that section)
- Test: `./scripts/validate-kit.sh`

**Interfaces:**
- Consumes: design §1–§3
- Produces: normative §21.9 text that SKILL/GUIDE can cite; templates path `state-templates/module-pack/`

- [x] **Step 1: Replace §21.9 body** with the Module Pack contract (tree with five files; self-containment; projection from traces not link-only; merge/manual rules; per-override honesty; Sales gate; link to templates). Keep prior root nine files. Remove “one folder or .md per major module” vagueness.

- [x] **Step 2: Run validate**

```bash
./scripts/validate-kit.sh
```

Expected: exit 0. Result: `Validated 24 skills, 25 rules, 9 agents.`

- [ ] **Step 3: Commit** (only if user requested commits; otherwise leave staged work uncommitted)

---

### Task 2: Add `state-templates/module-pack/` templates

**Files:**
- Create: `skills/global/deep-project-intelligence/state-templates/module-pack/README.md`
- Create: `…/DOMAIN.md`
- Create: `…/API_AND_UI.md`
- Create: `…/WORKFLOWS.md`
- Create: `…/INTEGRATION.md`
- Create: `…/Modules-README.md` (template for `Documentation/Modules/README.md`)
- Modify: `skills/global/deep-project-intelligence/state-templates/README.md` (index link)

**Interfaces:**
- Consumes: design §2 section contracts
- Produces: copy-targets the agent fills in the target repo (not pre-filled ERP content)

- [x] **Step 1: Write five templates + Modules index template** with Coverage stub, required headings, must/must-not, and `<!-- kit:mamdouh-engineering-kit -->`.

- [x] **Step 2: Point state-templates README at module-pack/**

- [x] **Step 3: Run validate** — exit 0.

---

### Task 3: Align SKILL + engineering-workflows + operator docs

**Files:**
- Modify: `skills/global/deep-project-intelligence/SKILL.md` (F–M paragraph)
- Modify: `skills/global/engineering-workflows/SKILL.md` (Deep Reconcile deliverable)
- Modify: `docs/GUIDE.md`, `README.md`, `QUICKSTART.md`, `INSTALLATION.md` (Architect Pack bullet)
- Modify: design status to approved

- [x] **Step 1: Update F–M / deliverable wording** to require `Documentation/Modules/<Module>/{README,DOMAIN,API_AND_UI,WORKFLOWS,INTEGRATION}.md` per §21.9; forbid pointer-only module notes.

- [x] **Step 2: Update the four operator doc copies** of the pack bullet to mention the five filenames. Also `kit-guide-ar.html`.

- [x] **Step 3: Mark design Status approved**

- [x] **Step 4: Run validate** — exit 0.

---

### Task 4: Spec coverage check (AC mapping)

**Files:** none (verification only)

- [x] **Step 1: Confirm AC-1…AC-4, AC-8** satisfied by §21.9 + templates + skill wording.
- [x] **Step 2: Confirm AC-5…AC-7** are documented as runtime documentation duties in §21.9 honesty rules (not kit-hardcoded ERP sentences).
- [x] **Step 3: Report results in chat**

---

## Spec coverage (self-review)

| Spec item | Task |
| --- | --- |
| §1 tree + self-containment | Task 1 |
| §2 five-file contracts | Task 2 |
| §3 projection / merge / Sales gate / narrow touch list | Task 1 + 3 |
| §4 remediation | Task 1 honesty rules + runtime note (not baked facts) |
| AC-8 no new engines | All tasks |
