# Deep Analysis State Templates

<!-- kit:mamdouh-engineering-kit -->

These files document the Project Intelligence v2 knowledge state layout. They are **not** live analysis state.

## Runtime vs kit templates

| Location | Purpose |
| --- | --- |
| This folder (`state-templates/`) | Kit documentation and empty JSON shapes |
| `<target-repo>/docs/deep-analysis/state/` | Runtime state created only by `project_state.py init` |

Do not ship pre-populated claims for a target application inside the kit.

## Source of truth

JSON under `docs/deep-analysis/state/` is authoritative. Markdown projections (for example `knowledge-claims.md`) are generated views.

## Initialize

```bash
python3 "$HOME/.cursor/skills/mamdouh-engineering-kit/global/deep-project-intelligence/project_state.py" init .
```

## Commands

I1: `init`, `validate`, `allocate`, `add-claim`, `project`, `sync-fingerprints`, `unlock --force`, `repair --store <name> --yes`

I2: `add-evidence`, `check-freshness`, `record-verification`, `write-verifier-pack`, `migrate-i2`

Operation-First (instructional mode): copy `operation-backlog.template.md` to the target repo as `docs/deep-analysis/operation-backlog.md` when running `operation_first`.

Architect Module Pack: use templates under `module-pack/` when writing `Documentation/Modules/<Module>/` (five files per module). See `reference.md` §21.9.

Pass 1 topic seed for ERP-like Plugin trees: `benchmark-topic-catalog.md` (§21.12) — seed `operation-backlog.md` from catalog × evidence in one pass.

## Safety

- Exclusive `.write.lock` (`O_CREAT|O_EXCL`)
- Corrupt JSON quarantined as `*.corrupt.<timestamp>.json`
- Unmarked `evidence-registry.md` preserved; projection goes to `evidence-registry.projected.md`
- Never overwrite `knowledge-catalog.md`

See `schemas.md` and `docs/architecture/project-intelligence-v2-design.md`.
