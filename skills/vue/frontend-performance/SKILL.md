---
name: frontend-performance
description: Improves Vue, React, or Next.js screen performance using evidence from the existing data-loading pattern. Use when a grid, screen, or bundle is slow. Does not add virtualization, a state library, or a cache layer without a measured cause.
---

<!-- kit:mamdouh-engineering-kit -->

# Frontend performance

Measure the path you intend to change, or read the code that already limits it (server paging, a taken count). Do not speed up a screen by changing its architecture.

## Locate the cost

Identify which of these the screen actually does:

- Loads every row, then pages in the browser (`b-table` or a MUI table over a full array)
- Requests one page from the API (the network is the limit; virtualizing the table does not help)
- Rebuilds a large Vuex state on every keystroke
- Watches a whole invoice with `deep: true`
- Recomputes taxes in a watcher and again in a computed property
- Imports a full library for one function (`lodash`, `moment`, a chart package) where the project already has a lighter import style
- Reads a large Dexie table on the UI thread during render

Say which one you found, with the file. If you cannot tell, the next step is a browser performance recording or the network response size, not a code change.

## Changes that match this ERP client

- When the API already accepts page, page size, and filters, bind `b-table` to that request the way a neighboring paged screen does. Do not load 10,000 lines to filter in JavaScript.
- Keep line-total math in a method or computed that depends on that line, not a deep watch on the document.
- Do not replace Vuex with a local copy of the same array "to avoid reactivity."
- A lookup that calls the API on every character should use the debounce the project already uses. Do not add a debounce library.
- For Next.js, a slow client fetch of data the Server Component could have loaded is a finding only if this route already uses that split. Do not convert the router style for one page.

## Flutter

- A janky list that already uses the app's paged API should keep using it. `ListView.builder` is appropriate when the widget already builds all children from a full in-memory list. Do not add a package for it.

## Do not

- Add virtual scroll, React Query, SWR, Pinia, or a web worker for one slow screen unless that mechanism is already in the project and the evidence points at it.
- Memoize everything. One computed that matches the neighboring component is enough.
- Change API page size globally.

## Output

```markdown
## Where the time goes
[evidence: payload, loop, or watcher, with file]

## Change
[the smallest edit]

## Why this does not change behavior
[same filters, same totals, same page size contract]

## Not done
[optimizations you refused because there was no evidence]
```
