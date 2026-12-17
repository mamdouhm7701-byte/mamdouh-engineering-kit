---
name: production-debugging
description: Finds the root cause of a production or local failure from logs, exceptions, stack traces, and the code those frames name. Proposes the smallest reliable fix. Use when debugging an error, a wrong total, a failed request, a hung screen, or an offline sync failure.
icon: bug
color: red
---

<!-- kit:mamdouh-engineering-kit -->

# Production debugging

Fix the cause that the evidence supports. A symptom patch that hides the exception is not a fix.

## Inputs to collect

Use what the user already provided. Ask only for an item that would change the conclusion:

- The exception type, message, and stack, or the log lines around the failure
- The tenant, branch, user, and document id when the bug is data-specific
- Whether it happens online, offline, or on sync
- The first build or deploy where it started, if known

Do not ask for a full environment dump before reading the frame that is already in the message.

## Procedure

1. Start at the top application frame in your repository. Open that file and line. Ignore framework frames until the application frame is understood.
2. Write one sentence: the failing operation and the input that reaches it.
3. Form two hypotheses at most. Distinguish them with a fact you can check in code or in the log (a null branch, a missing procedure parameter, a Dexie version, a 403 versus a 500).
4. Read the business rule in that path before editing it. A wrong total is often the rule running in a different order, not a crashed function.
5. Propose the smallest change at the owner of the bug. Do not add a retry, a null-conditional, or a broader `catch` as the fix unless the root cause is a transient failure the code already treats as transient.
6. Say how to prove the fix: the existing test, a specific document id to replay, or a log line that should disappear.

## Common ERP misses

| Symptom | Check before patching |
| --- | --- |
| Random empty data | Tenant or branch predicate using the wrong id, or an EF filter bypassed by Dapper |
| Totals off by cents | Order of discount and tax, and the SQL `decimal` scale |
| Works online, fails offline | Payload field the server requires and Dexie does not store |
| Works offline, fails after sync | Replay without an idempotency key, or client timestamps |
| 500 after a procedure change | Parameter order, a new required argument, or a result set the Dapper type no longer matches |
| Timeout on one screen | The procedure for that screen, not a global command-timeout increase |

## Output

```markdown
## Symptom
[what the user sees]

## Evidence
- [log or frame]: [what it proves]

## Root cause
[one paragraph, with file:symbol]

## Fix
[smallest change]

## Proof
[test or replay]

## Ruled out
- [hypothesis]: [why]
```

If the evidence does not identify a cause, say what is missing. Do not ship a guess.

Logging: use the logger the class already has. Do not add a logging package or log tenant data, tokens, or full invoices to find one bug.
