---
name: safe-refactoring
description: Performs a small, behavior-preserving refactor only when one was requested or a change cannot be made safely in place. Preserves public contracts, avoids unrelated edits, and lists regression risks. Use when the user asks to refactor, extract, rename internally, or clean up a specific area.
---

<!-- kit:mamdouh-engineering-kit -->

# Safe refactoring

A refactor keeps observable behavior. If the result changes a total, a payload, a route, or a query result, it is a behavior change and belongs in `senior-engineer-workflow`, not here.

If the user did not ask for a refactor, do not do one.

## Allowed

- Extract a private method inside the same type when a requested bug fix is unsafe in a 200-line function.
- Rename a private local or a file-private helper when every reference is in the diff and updated.
- Share one existing private helper that the file already should call, instead of copying a block.

## Not allowed

- Renaming public methods, controller routes, DTO properties, JSON names, stored-procedure parameters, Vuex mutations, component events, or Dexie store names.
- Moving types across projects, splitting a file into a new folder, or introducing an interface with one implementation.
- Formatting, reordering usings, or "simplifying" code outside the extracted block.
- Changing null handling, enumeration order, rounding, or exception type as a side effect of the move.

## Procedure

1. Quote the behavior that must stay the same. Point at the test or the caller that proves it.
2. List every reference of the symbol you will move. Use search. Do not rely on the compiler you have not run.
3. Move the code without changing conditions, order of operations, or the exceptions thrown.
4. Build or run the tests that call the public entry point.
5. Read `git diff` and confirm the public signatures are unchanged.

## Regression risks to list

- DI lifetime of anything the extracted method now closes over
- `this` binding in a Vue method moved to a helper
- EF change-tracker behavior if a query was split
- Dapper result order if a reader was reordered
- Overloads that used optional parameters
- Serializers that bind by constructor parameter name

## Output

```markdown
## Preserved contract
[signature, route, or store name that did not change]

## Move
[from] → [to]

## References updated
- [path]

## Checks
[command, exit code, summary — or NOT RUN]

## Regression risks
- [risk that tests do not cover]
```

If you cannot prove the behavior is unchanged, stop and say what evidence is missing. Do not merge the refactor.
