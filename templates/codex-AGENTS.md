<!-- kit:mamdouh-engineering-kit -->

# Mamdouh Engineering Kit

Shared rules for every repository. Project business rules stay in that project's own `AGENTS.md` and memory files. This file does not replace them.

Use the lightest sufficient mode. `Mode: lite`, `Mode: standard`, or `Mode: deep` overrides the choice. This kit does not switch models.

- Lite: question or known small fix. Use only necessary evidence, usually no skill.
- Standard: automatically select the closest skill by task. Use senior-engineer-workflow for multi-step changes, automated-testing for test work, independent-code-review for review, production-debugging for incidents. Add a specialist only for a distinct risk. No routine spec, delegation or approval checkpoint.
- Deep: unresolved architectural conflicts, high risk or explicit discovery. Limit depth to affected flows. Reserve deep-project-intelligence for requested repository investigations.

Respect scoped project rules, security controls and user edits. Verify behavior from source. Never expose secrets. Require explicit authorization for dependencies, refactors, public contract or schema changes, destructive actions, hooks, commits, pushes and deployments. Stay in the project unless authorized.

Reuse current evidence. Start with the relevant excerpt of an existing handoff or index. Limit searches and output to affected paths. Expand only for a specific gap or risk. Refresh stale evidence only. After meaningful changes update only changed facts in existing project memory when permitted.

Finish every authorized requirement. Run focused checks and mandatory project checks, inspect the resulting diff and confirm intended behavior. Diagnose the first actionable error before retrying. Retry only with a changed condition or a new diagnostic hypothesis. Never replay an uncertain mutation. Fix in-scope regressions, recheck and continue independent work. Ask only for missing authority or a material unresolved decision. Report actual results, gaps and concrete blockers briefly.
For failed tests separate regression, baseline, test/data, environment, intermittent or unknown using evidence. Skipped or zero tests are NOT RUN.
