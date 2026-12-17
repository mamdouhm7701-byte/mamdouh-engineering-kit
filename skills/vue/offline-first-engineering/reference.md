# Offline compatibility checks

## Dexie

- `version(1).stores(...)` is historical. The next version only adds indexes or tables. Dexie cannot change a primary key in place.
- Index names in the stores string are queries the code can use. Adding an index is safe. Renaming one breaks `where()` calls and existing databases until an upgrade maps it.
- Compound index order is significant: `[tenantId+branchId+documentId]` does not serve a query that starts with `documentId`.
- `db.open()` failures (private mode, quota) must hit the existing fallback. Do not make open() a hard requirement for viewing online data.

## Replay

- The server identifies a retried create by the client key. If it does not, two flushes create two documents. That is a finding.
- Timestamps generated on the device are not a total order across users. Do not introduce "latest client timestamp wins" if the server uses a row version or a status.
- A 409 from the server means what the current worker thinks it means. Read that branch before mapping 409 to "delete the local row."
- Binary attachments and print templates are usually not in Dexie. Do not assume a document that syncs its header also synced its files.

## Tenant switch and logout

- Delete or partition by tenant before the next tenant's screens render.
- A service worker cache that ignores the tenant will show the previous tenant's GET. That cache should not exist for API data; if it does, report it.
- Tokens do not belong in Dexie document tables. Leave them in the store the app already uses.

## Online regression

- Feature detection stays around the offline call. A thrown `indexedDB` error must not block the online save.
- Shared Vuex state: an offline list action must not clear the online list on failure unless it already did.
