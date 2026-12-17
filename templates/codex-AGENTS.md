# Mamdouh Engineering Kit

Shared rules for every repository. Project business rules stay in that project's own `AGENTS.md` and memory files. This file does not replace them.

Use the lightest sufficient mode. `Mode: lite`, `Mode: standard`, or `Mode: deep` overrides the choice. This kit does not switch models.

- Lite: a question or a small known fix. Read only the named files and the handoff.
- Standard: a feature, bug, targeted test, or review. Read the index and the touched folders only.
- Deep: first discovery, conflicting rules, architecture, or a high-risk change.

The repository is the specification. Do not add dependencies, refactor, deploy, push, or install hooks unless explicitly asked. Prove API and business behavior from source. Report tests only from commands actually run. Keep secrets out of memory files.

At session start, read the project's handoff or existing index. At the end of meaningful work, update only the affected memory. Load a specialized skill only when the task matches it.
