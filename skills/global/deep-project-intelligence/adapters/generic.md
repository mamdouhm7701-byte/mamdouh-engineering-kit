# Generic adapter

<!-- kit:mamdouh-engineering-kit -->

Use when no specific framework adapter fits, or alongside a specific adapter for shared concerns.

## Bootstrap and lifecycle

- Find `main`, `index`, `Program`, `app`, or host entry files from manifests and scripts.
- Trace config load order from files cited by the entry point.
- Record startup and shutdown hooks only with registration evidence.

## Middleware / pipeline

- Search for middleware, filters, interceptors, hooks, plugins, and wrappers.
- For each hit, run the 15 questions in `reference.md` §12.
- Do not assume global application from file presence alone.

## Runtime tracing

- Enumerate HTTP routes, CLI commands, jobs, consumers, and UI entry actions from code.
- Trace each important entry with `reference.md` §13 using stack-neutral hop names.
- Mark dynamic dispatch and reflection as `Needs Investigation` until resolved.
