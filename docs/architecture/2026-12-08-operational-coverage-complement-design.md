# Operational coverage complement (stock depth + run-the-system depth)

**Status:** APPROVED — encoded in DPI §21.5 items 21–27 + Pass 1 spine  
**Date:** 2026-12-08  
**Marker:** `kit:mamdouh-engineering-kit`

## Problem

Post-run Module Packs that emphasize stock/dealer/GL side effects still omit run-the-system surfaces (Organization admin, host bootstrap, AI stream, sales create validation detail, finance masters, Mobile non-invoice APIs, screen maps). Side-effect packs and operational packs are complementary; either alone is incomplete.

## Decision

Extend Pass 1 and the §21.5 predicate (items 21–27) and projection gate (items 8–10). Keep this-tree idempotency and facade≠job honesty. Do not weaken Module Pack five-file shape or stock/GL depth. Do not remediate a target ERP’s docs in the kit repo.

## Conflicts (prefer opened middleware/handlers in the target tree)

- Idempotency protected routes: document only the opened middleware predicate.  
- Sales `UpdateItemBalance`: schedule vs in-request write only from the opened override/job body.
