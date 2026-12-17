# Benchmark topic catalog (Pass 1)

<!-- kit:mamdouh-engineering-kit -->

**Purpose:** one complete Pass 1 topic set for ERP-like Plugin trees. When a matching handler, route, config key, or project exists in **this** repository’s evidence, the topic is a Pass 1 backlog row until Body-traced or explicitly `Not opened` with search.

**Rules**

- Do **not** wait for an external gap report to discover these topics. Seed the backlog from this catalog × evidence in one pass.
- Prefer **this tree’s** opened code over any prior documentation when they disagree.
- Never copy foreign-tree helper names that are absent here.
- Pass 2 sales siblings (POS, restaurant, sales-return, concrete, …) do **not** clear missing Pass 1 rows below.
- Proof report Topic coverage uses these rows as the denominator for topics present in evidence.

---

## Root / system maps

1. Solution map: host references; projects **outside** main `.sln`; duplicate project refs; Framework-era reporting hosts (**name each** Framework project found); missing test projects when verified absent; target frameworks (e.g. `net9.0`) from opened csproj.  
2. ConnectionStrings **key names** only (e.g. Application, second-product, Administration, Hangfire, SignalR, AuditTrail — exact names from opened config).  
3. Second product/host path that selects a different database.  
4. Facade `Register*` **order**; which business modules have **no** Register* (e.g. Purchase/Mobile when absent).  
5. Startup: CORS, SignalR/backplane, HttpClients, hosted tasks.  
6. Frontend stack: state library (e.g. Vuex), HTTP client (e.g. axios), router **mode**, UI kit, form validation, i18n/locale files, permission directive (e.g. `v-permission`); entry; **build modes** (demo/qc/hotfix or as in files); `VUE_APP_*` / equivalent **key names** (never secret values).  
7. Appsettings **config groups** by name when present (Mail, SMS, Storage, integration keys, …) — names only.  
8. Database projects map + **procedure/view/function/index inventory** (counts/paths; open bodies only as needed for ops); which business ops live in SQL vs C#. Include unpost/aggregate/transfer/tenant-populate/safe-payment/dealer-statement helpers when files exist — Body-traced or named `Not opened`.  
9. Posting helpers: duplicate copies of the same posting query; dynamic SQL on posting path; unpost procedure when present.  
10. Jobs surface (Hangfire or equivalent) as registered — bodies only when scheduled from an investigated op.  
11. Cross-module create flows for standard sales and purchase (or `Not opened`).  
11a. **Idempotency / duplicate-submit:** describe only the predicate in **this** tree’s middleware (exact path contains / verb rules). Never invent helpers absent here (e.g. foreign `IsPurchaseCreatePath` / `IsInventoryCreatePath`).

---

## Sales (standard invoice)

12. Create: discount **equation** + user max-discount + named errors.  
13. Create: credit-sale permission; **NoOpenSafeFound** / receive-safe rules; Result checked vs discarded.  
14. Create: full `ValidateBalance` branch order (including PerfectlyMade / empty components → item balance **before** empty-`if` / components balance); caller discard cite.  
15. Create: `GetItem` (or equivalent) shadowing / outer-instance bugs when opened.  
16. Create: line cost freeze — name cost helper/SP; how edit **screen** reads cost.  
17. Create: history-line / `ImmediatelyUpdateItemBalanceOnSales` (or equivalent) gating.  
18. Create: open `UpdateItemBalance` **body** — in-request `ItemStores` write and/or schedule-only (this tree only); dealer job; restaurant/perfectly-made side paths when present.  
19. Create after-save: source consumed qty; QR job schedule; auto-posting job; agent/visit; try/catch still returns id.  
20. Delete: posted guard; stock restore vs no-op override; dealer job on delete.  
21. Document-type card + Effect contract for standard sales.  
22. Other item-transaction types: each family Body-traced **or** listed `Not opened` (do not narrate from sales).

---

## Purchase

23. Create: positive sign, flags, taxes/net, reference validation, safe/NoOpenSafeFound, history, in-request balance update, posting (result checked/discarded), dealer supplier job, source consumed.  
24. Create: expenses, serials, secure source, cost helpers (`UpdateItemCostPrice` / PerfectlyMade variant when present).  
25. Edit: blocked when add-order (or equivalent) exists; other edit gates opened.  
26. Delete: posted guard behavior for this type.  
27. Purchase **return** (create/delete as present).  
28. Purchase **order** (+ PO payment when present).

---

## Inventory (beyond stocktaking)

29. Shared create path (base handler steps).  
30. Shared edit path.  
31. Shared delete path.  
32. Addition / add order.  
33. Exchange / issue order.  
34. Damage / scrap settlement.  
35. Storage / warehouse **transfer**.  
36. Stocktaking create + **close** (each save/post boundary; shortage/overflow).  
37. Balance calculation equation when opened (e.g. OpeningBalance + SUM history).  
38. Dealer balance path (assign vs sum when both appear); facade **and** job/`Execute`.

---

## Accounts / GL

39. Post: `GetTransactionsForPosting` (or equivalent) does **not** insert voucher; flag clearing for periodic stocktaking; posted-flag update.  
40. Unpost.  
41. Manual voucher create + delete.  
42. Chart of accounts create (validator Result checked/discarded) + delete.  
43. Cost centers; account groups; edit voucher/account when present — else `Not opened`.

---

## Financial

44. Collection create (+ allocation, location/visit, safe, auto-post, dealer job).  
45. Payment create (same family as needed).  
46. Collection/payment **edit** and **delete** (posted guard; attachment non-revert when opened).  
47. Discount (customer/supplier) create, edit, delete.  
48. Expense / income / transfer create + delete.  
49. Expense/income/transfer **edit**.  
50. Income/expense **line items** + automatic account creation.  
51. Master data: bank, safe, payment method create/delete (and edit when present).  
52. Purchase-order payment.  
53. `HandleSourceTransactionId` (or equivalent) **body** (e.g. clears PostedVoucherId without deleting line).  
54. Cost centers / account groups if owned here; allowance movements; settlements/transfers already covered above.

---

## Organization / identity

55. Authenticate / login (`Users` auth) — not password-change alone.  
56. Change password **steps**.  
57. Create / edit / delete **branch** (logo, scrap accounts, agent, extra tax, `ValidateManualVouchers` when present).  
58. Create / edit / delete **user**.  
59. Company edit.  
60. Favorites.  
61. Support **tickets**.  
62. Closed / locked **period** enforcement.  
63. Fiscal-year **validation** (rules, not lookup-only).  
64. Licensing / GL-status flag.

---

## Mobile

65. Item-transaction create — full **type table**.  
66. Item-transaction **edit** (including named editing-sales-not-available errors).  
67. Item-transaction **delete** (including return-purchase → delete PO when opened).  
68. Bulk invoices.  
69. Collections / payments / customers / branch flags (e.g. SetDisplayCustomerBalance).

---

## AI

70. Stream endpoint + **SSE** shape (`data:` / `[DONE]`).  
71. `SendStream` / turn path: admission/busy limits, timeout clamp, history authority.  
72. Tool loop (round limit, complete-chat rules).  
73. Sales-summary tool **body** + DB proc name when opened.  
74. Chat **monitor**.  
75. Provider client: retry / fallback models.  
76. Capabilities shortcut vs full stream.  
77. **Enumerate registered tool class/names** (full list from registration) even when most bodies stay `Not opened`.  
78. Chat UI screen file (e.g. `Chat.vue`) linked to stream route when present.

---

## Daily developer map (screens, read/settings paths, SQL names)

Document-create/delete parity alone is **not** enough. When evidence exists, Pass 1 / projection must also fill:

79. **Screen map (write ops):** every investigated create/edit/delete/post path that has a UI → Vue (or client) **file + route**, permission, controller/action in that module’s `API_AND_UI.md` (not route string alone). Minimum org/finance/inventory screens when those ops were investigated: purchase invoice, item card, voucher edit, posting screen, chart of accounts, dashboard/home, branches, users, company, tickets, change-password, login (POST path — not “file exists” alone), AI chat.  
80. **Read / copy / settings / lookup routes:** inventory controllers for copy-voucher, opening/closing voucher, voucher data migration, bulk post, tree lookups, password reset, HR token, company logo, branch-in-use check, purchase-order reference-number, and similar — list in `API_AND_UI` / root frontend with Body-traced **or** `Not opened` (handler may stay unopened; **route+screen discovery is required**).  
81. **SQL catalog beyond ops used on create:** name `GetTransactionsForUnPosting`, aggregate-for-posting (`GetItemTransactionsAggregateForPosting` or equivalent), `TransferItemStores`, `PopulateNewTenant`, `GetSafeTransactionPayments` (or equivalent), dealer account-statement views (e.g. `DealerAccountStatementView`), number-conversion functions, and indexes when files exist — cite path; body optional / `Not opened`.  
82. Root `FRONTEND_ARCHITECTURE.md` and `DATABASE_ARCHITECTURE.md` must carry items 6–8 and 79–81; thin org/frontend prose without screen/SQL tables fails the daily-map bar even if WORKFLOWS ops are complete.

---

## Explicitly Pass 2 (only after Pass 1 catalog rows that exist in evidence are done)

- POS, restaurant, sales return, concrete sales/delivery, quotations, sales orders, contracts, reservations, under-review.  
- Safe open/close as standalone ops.  
- ZATCA / QR job **Execute** bodies.  
- Offline queue / sync integrations (e.g. SnaPos) bodies.  
- Manufacturing delete and other families not in the Pass 1 list above.

Pass 2 prose written while any Pass 1 catalog row that exists in evidence is still empty ⇒ **failed** run.

---

## Done bar (all three layers)

A run is **not** complete when only layer A passes:

| Layer | Must show |
| --- | --- |
| **A — Document ops** | Create/edit/delete/post/unpost for catalog families present in evidence; Effect contracts; Pass 2 extras optional only after A+B+C |
| **B — Daily developer map** | Items 79–82: Vue file+route for investigated write ops; read/settings/lookup route inventory; SQL names beyond create-path scripts; AI tool **name** list |
| **C — Root stack facts** | Items 1–11a: TFMs, Framework project names, connection key names, Register* order, Vuex/axios/router/build/`VUE_APP_*`, config group names, DB project map, this-tree idempotency |

Proof report Topic coverage must count **A + B + C** rows present in evidence (covered / partial / missing). Word count is not a success metric.
