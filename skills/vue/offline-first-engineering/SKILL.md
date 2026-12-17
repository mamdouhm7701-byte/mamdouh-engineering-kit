---
name: offline-first-engineering
description: Changes IndexedDB, Dexie, service workers, and the local sync worker without breaking the online ERP path. Use when editing offline storage, sync, conflict handling, or cached tenant data. Preserves existing online behavior and already-stored local rows.
---

<!-- kit:mamdouh-engineering-kit -->

# Offline-first engineering

Offline support is a second path into the same business operation. The online path is the one that must keep working when the browser has no worker and no IndexedDB data.

Schema and sync checks are in [reference.md](reference.md).

## Before editing

1. Open the Dexie database class and the highest `version()`.
2. Open the online function the offline action mirrors (the Vuex action or API service).
3. Open the worker message it sends, and the server endpoint that receives the replay.
4. Find how logout and tenant switch clear local data.

## Schema changes

- Add `version(n + 1)`. Do not edit the `stores()` string of a version that users may already have.
- Do not change a primary key. Add an index in the new version instead.
- A new required property needs a default in the upgrade callback for rows already stored. The server must also accept a replay that still lacks the field, or the upgrade must backfill it before sync.
- Keep tenant identity in the primary key or a required index if the current schema partitions by tenant. If it does not, say so before adding a partition. A new key changes every existing row.

## Sync

- Reuse the queue and the idempotency key the worker already sends (client document id, row id, or replay token). Do not add a second queue.
- A failed replay stays in the queue with the existing retry and error status. Do not drop the row on the first 4xx unless the current worker already treats that status as permanent.
- Do not apply a server total locally and then replay a client total that overwrites it, unless that is the current conflict policy. Read the policy and follow it.
- Ordering: if the worker sends creates before updates, keep that order when you add a message type.

## Service worker

- Authenticated ERP GET requests follow the existing strategy. Do not add a cache-first rule for `/api` responses that contain tenant data.
- Do not call `skipWaiting()` or `clients.claim()` to "make the fix appear" unless the user asked for a worker lifecycle change.
- A precache list change must not include API responses or user documents.

## Online behavior

After the change, the same screen with IndexedDB unavailable must still call the existing API. Prove that from the code path: the online action is intact, and the offline branch is the one you edited.

## Output

```markdown
## Online path
[unchanged entry, file:symbol]

## Offline path
[schema version, queue, endpoint]

## Stored-data compatibility
[upgrade behavior for old rows]

## Tenant partition
[key, or gap]

## Not changed
[worker lifecycle, conflict policy, online action]
```
