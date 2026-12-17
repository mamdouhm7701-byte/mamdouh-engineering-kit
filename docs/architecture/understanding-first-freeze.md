# Understanding-First Freeze

**Status:** Approved  
**Date:** 2026-12-08  
**Marker:** `kit:mamdouh-engineering-kit`

## Problem

The kit grew phases, subagents, claims/evidence, freshness/verification, operation backlogs, acceptance criteria, and validation runs. That machinery started serving the kit itself instead of the real goal: **open a repository and deeply understand it**.

A single continuous Principal-Architect prompt already produced deeper end-to-end operational understanding than the kit’s expanded procedure. That is evidence, not nostalgia.

## Goal

Build a tool that **understands projects**. Documentation is an output of understanding, not the mission.

## Success criterion (only one)

> If I open a new repository and run the kit, can I get the same kind and depth of understanding the original single prompt achieved — without intervening at every stage?

Not: file count, test count, agent count, or coverage cosmetics.

## Decisions

1. **Freeze** further kit feature work: no new tools, engines, agents, or mandatory multi-operation validation campaigns — **except** the Incremental Code Intelligence path that extends existing I1/I2 + inventory (`intelligence_index.py`, transitive freshness, metrics). That path must not weaken §21.5 / §21.9 depth.
2. **`operation_first` is the default** path for Deep Project Intelligence / “understand this project.”
3. **`full` (Phases 0–11)** is opt-in only when the user explicitly wants a documentation/reconciliation campaign.
4. **I1/I2 + intelligence indexes** record evidence for incremental reuse on subsequent runs. They are not a substitute for the Operation Investigation Loop or Module Pack prose. First-run depth stays mandatory.
5. **Autonomy:** the agent selects critical operations from source evidence and continues the investigation. It does not block on per-stage user confirmation. The user may interrupt to narrow or defer.
6. Operation Backlog / traces exist only so a long investigation can **resume** and stay honest about unknowns — not as bureaucracy that replaces understanding.

## Non-goals (frozen)

- Five-operation ERP validation as a kit gate
- New verification engines, gap engines, or benchmark harnesses
- Expanding phase theater for its own sake
- Treating “docs written” as proof the project was understood
- Further expansion of the Pass 1 `benchmark-topic-catalog.md` from successive external gap reports — the catalog already encodes document ops **and** the daily developer map (screens, read/settings routes, SQL catalog, root stack). Fix bugs in enforcement; do not grow the kit by chasing the next comparison table.

## Pass 1 catalog (frozen complete)

`skills/global/deep-project-intelligence/state-templates/benchmark-topic-catalog.md` is the single seed for ERP-like understanding runs. Done = layers **A** (document ops) + **B** (daily map) + **C** (root stack). Document-ops-only runs fail even when WORKFLOWS section counts match a prior pack.

## Original prompt spine (preserved as intent)

1. Map the repository from evidence  
2. Understand backend, frontend, and database  
3. Select important operations  
4. Trace each from UI to persistence  
5. Understand business logic and side effects  
6. Find relationships and risks  
7. Document what was actually understood  

One continuous investigation. Documentation last. Never invent rules. Never claim uninspected areas are done.
