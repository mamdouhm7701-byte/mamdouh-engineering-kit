---
name: codebase-intelligence
description: Maps an existing codebase from evidence before any edit. Traces architecture, conventions, dependencies, and execution flow for the language and framework the files show. Use before modifying unfamiliar code, when the user asks how a feature works, or when architecture is unclear. Never assume a pattern that the files do not show.
---

<!-- kit:mamdouh-engineering-kit -->

# Codebase intelligence

Do not propose or apply a change until the behavior is visible in the files. "This kind of project usually..." is not evidence.

## Procedure

1. State the question you are answering in one sentence.
2. Locate the entry point. Search for the symbol, route, screen, or procedure. Then open the files. If the symbol is not in this repository, search the other project folders beside it: the children of the parent directory that contain a manifest or a `.git` directory. Open the match and cite its path. Do not search above that parent.
3. Walk callers and callees one direction at a time: UI or controller, application service or MediatR handler, EF or Dapper or Prisma, stored procedure, and the offline store if one exists.
4. Record the convention from the files you opened, not from a template:
   - Where DI is registered, and whether MediatR scans an assembly
   - Whether writes go through EF, Dapper, a stored procedure, or Prisma
   - The JSON library and property casing
   - Vue 2 Options API versus Composition API, and which Vuex module owns the screen
   - Flutter state library and feature folder
   - Nest module boundaries and the Prisma client wrapper
   - Next.js App Router versus Pages Router
5. For ERP data, search `TenantId`, `BranchId`, and `ObjectId` in the path you traced. Record where the tenant value comes from. If a name is missing, write "not found".
6. Stop when you can name the files a change would touch. Do not read the whole repository. This stop does not apply while `project-intelligence` is filling Behavior sections. That pass finishes every project file.

## What to open first

| Signal | Open |
| --- | --- |
| C# API | The action or handler, its DTO, the DI registration, one existing caller |
| SQL | The procedure, then the Dapper or EF call site |
| Vue screen | The `.vue` file, the Vuex module, the API service method |
| Offline | The Dexie schema version, the sync function, the online service it mirrors |
| Flutter | The widget, its state object, the repository it calls |
| Nest | The controller, the module providers, the Prisma call |
| Next | The route file, the form, the server or client fetch |
| Any other stack | The manifest, the entry point it names, and the function that entry point calls |

## Output

```markdown
## Scope
[One sentence]

## Flow
1. [file:symbol] → [file:symbol] → [database object or store]

## Conventions observed
- [convention]: [path]

## Data and tenancy
- Tenant source: [path, or not found]
- Branch behavior: [path, or not found]
- ObjectId means: [what the code uses it as, or not found]

## Likely files for a change
- [path] — [why]

## Not found
- [anything you refused to guess]
```

## Do not

- Draw a target architecture and then look for it.
- Recommend a rewrite, a new layer, or a new package in this report.
- Treat a folder name (`Application`, `Domain`, `features`) as proof of the pattern inside it.
