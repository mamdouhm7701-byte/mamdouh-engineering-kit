# Incremental Code Intelligence Engine

**Status:** APPROVED — implemented Stages A–F (extend I1/I2)  
**Date:** 2026-12-08  
**Marker:** `kit:mamdouh-engineering-kit`

## Decision

Extend `inventory.py` + `project_state.py` with `intelligence_index.py`. Do not create a parallel evidence database. Lift the understanding-first freeze **only** for this incremental path.

## Principle

Do not make DPI faster by understanding less. First run retains full §21.5 / §21.9 depth. Subsequent runs reuse valid evidence, invalidate dependency-affected findings, and reinvestigate only what changed.

## Components

| Stage | Deliverable |
| --- | --- |
| A | Incremental `repo_index.json` (fingerprint skip) |
| B | Mandatory evidence recording + `find-evidence` reuse |
| C | Transitive `check-freshness` + `needs_revalidation` |
| D | `symbol_index` / `call_graph` / `sql_index` extractors |
| E | `doc-lock` for parallel Module Pack writes |
| F | `run_metrics.json`, SKILL/reference/docs |

## Commands

```bash
project_state.py init .
intelligence_index.py update .          # [--full]
project_state.py check-freshness .      # [--full-audit] [--write-report]
project_state.py find-evidence . --path P --symbol S
project_state.py doc-lock . --module Sales
project_state.py record-metrics . --json '{...}'
```
