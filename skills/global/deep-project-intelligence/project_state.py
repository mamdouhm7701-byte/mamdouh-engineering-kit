#!/usr/bin/env python3
"""Project Intelligence v2 — I1+I2 knowledge state manager (stdlib only).

Canonical JSON under <repo>/docs/deep-analysis/state/; Markdown is projection.
I2: evidence lifecycle, freshness (live hashes), independent verification records.
Never modifies application source. Never owns inventory/discover behavior.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "pi-v2.0"
PROJECTED_MARKER = "<!-- deep-analysis:projected-from-state -->"
MANUAL_MARKER = "<!-- deep-analysis:manual -->"
LOCK_NAME = ".write.lock"
LOCK_TTL_HOURS = 6
SEQUENCE_KINDS = ("CLM", "EVD", "INV", "APR", "EXE", "VER", "REQ", "SNP")

CATEGORIES = frozenset(
    {
        "Architecture",
        "Module",
        "Component",
        "UI Action",
        "Execution Flow",
        "API",
        "Controller",
        "Service",
        "Business Rule",
        "Database",
        "Stored Procedure",
        "Data Mutation",
        "Integration",
        "Background Job",
        "Security",
        "Configuration",
        "Failure Scenario",
        "Recovery",
        "Performance",
        "Operational Behavior",
    }
)
SOURCE_TYPES = frozenset({"implementation", "documentation", "inference", "runtime", "human"})
CONFIDENCES = frozenset({"high", "medium", "low"})
VERIFICATION_STATUSES = frozenset(
    {"verified", "partially_verified", "unverified", "rejected", "conflicted", "stale"}
)
FRESHNESSES = frozenset({"fresh", "possibly_stale", "stale"})
EVIDENCE_KINDS = frozenset(
    {
        "source_excerpt",
        "config",
        "test",
        "trace_segment",
        "doc_section",
        "git_history",
        "absence_search",
        "sql_object",
        "job_registration",
        "integration_call",
    }
)
EVIDENCE_LAYERS = frozenset(
    {"frontend", "backend", "database", "job", "integration", "config", "test", "unknown"}
)
EVIDENCE_PROVENANCE = frozenset({"investigation", "verification", "import", "human", "sync"})
EVIDENCE_VALIDITY = frozenset(
    {
        "valid",
        "needs_revalidation",
        "path_missing",
        "content_changed",
        "symbol_unresolved",
        "integrity_failed",
        "superseded",
    }
)
VER_RESULTS = frozenset(
    {"verified", "partially_verified", "unverified", "rejected", "conflicted"}
)
VERIFIED_LIKE = frozenset({"verified", "partially_verified"})
DEFAULT_FORBIDDEN_REL = (
    "docs/deep-analysis/state/benchmark/requirements.json",
    "docs/deep-analysis/state/benchmark/reconciliation.json",
    "docs/deep-analysis/state/investigator_notes.md",
    "docs/deep-analysis/state/investigator_conclusions.md",
)

STORE_FILES = (
    "run.json",
    "id_sequences.json",
    "claims.json",
    "evidence.json",
    "claim_deps.json",
    "fingerprints.json",
    "aliases.json",
    "verifications.json",
)

# Incremental intelligence indexes (additive; created by init / intelligence_index).
INDEX_STORE_FILES = (
    "repo_index.json",
    "symbol_index.json",
    "call_graph.json",
    "sql_index.json",
    "run_metrics.json",
)


def fail(message: str, code: int = 1) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(code)


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def kit_version() -> str:
    version_path = Path(__file__).resolve().parents[3] / "VERSION"
    if version_path.is_file():
        return version_path.read_text(encoding="utf-8").strip() or "unknown"
    return "unknown"


def inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def write_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        if path.exists():
            mode = (path.stat().st_mode & 0o777) | 0o600
        else:
            current_umask = os.umask(0)
            os.umask(current_umask)
            mode = 0o666 & ~current_umask
        os.chmod(tmp_path, mode)
        os.replace(tmp_path, path)
    except BaseException:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


def deep_analysis_dir(repo: Path) -> Path:
    return (repo / "docs" / "deep-analysis").resolve()


def default_state_dir(repo: Path) -> Path:
    return (deep_analysis_dir(repo) / "state").resolve()


def resolve_repo(raw: str) -> Path:
    repo = Path(raw).resolve()
    if not repo.is_dir():
        fail(f"Repository does not exist: {repo}")
    return repo


def ensure_state_path(repo: Path, state: Path, *, must_exist: bool = False) -> Path:
    deep = deep_analysis_dir(repo)
    git_dir = (repo / ".git").resolve()
    # Resolve through symlinks when the path exists; otherwise resolve parents only.
    if state.exists() or state.is_symlink():
        resolved = state.resolve()
    else:
        resolved = state.parent.resolve() / state.name
    if not inside(resolved, repo):
        fail(f"Refusing state path outside repository: {resolved}")
    try:
        resolved.relative_to(deep)
    except ValueError:
        fail(f"Refusing state path outside docs/deep-analysis: {resolved}")
    # Approved write root is docs/deep-analysis/state (or a directory named state under deep-analysis).
    if resolved.name != "state":
        fail(f"Refusing state path that is not a 'state' directory: {resolved}")
    if git_dir.exists() and (resolved == git_dir or inside(resolved, git_dir)):
        fail(f"Refusing to write inside .git: {resolved}")
    if must_exist and not resolved.is_dir():
        fail(f"State directory missing: {resolved}")
    return resolved


def parse_output_arg(repo: Path, output: str | None) -> Path:
    if output is None:
        return default_state_dir(repo)
    candidate = Path(output)
    if not candidate.is_absolute():
        candidate = (repo / candidate).resolve()
    else:
        candidate = candidate.resolve()
    return ensure_state_path(repo, candidate)


def empty_run() -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "updated_at": utc_now(),
        "run_id": None,
        "mode": "full",
        "status": "idle",
        "toolkit_version": kit_version(),
        "checkpoint_ref": "docs/deep-analysis/.checkpoint.json",
        "supervised": False,
    }


def empty_sequences() -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "updated_at": utc_now(),
        "sequences": {kind: 0 for kind in SEQUENCE_KINDS},
    }


def empty_claims() -> dict[str, Any]:
    return {"schema_version": SCHEMA_VERSION, "updated_at": utc_now(), "claims": []}


def empty_evidence() -> dict[str, Any]:
    return {"schema_version": SCHEMA_VERSION, "updated_at": utc_now(), "evidence": []}


def empty_deps() -> dict[str, Any]:
    return {"schema_version": SCHEMA_VERSION, "updated_at": utc_now(), "deps": []}


def empty_fingerprints() -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "updated_at": utc_now(),
        "repo_fingerprint": None,
        "files": {},
    }


def empty_aliases() -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "updated_at": utc_now(),
        "aliases": {
            "VERIFIED": {"evidence_tag": "VERIFIED", "verification_status_hint": "verified"},
            "INFERRED": {"evidence_tag": "INFERRED", "source_type_hint": "inference"},
            "UNKNOWN": {"evidence_tag": "UNKNOWN"},
            "NEEDS INVESTIGATION": {"evidence_tag": "NEEDS INVESTIGATION"},
        },
    }


def empty_verifications() -> dict[str, Any]:
    return {"schema_version": SCHEMA_VERSION, "updated_at": utc_now(), "decisions": []}


def sha256_hex(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def sha256_path_string(normalized_path: str) -> str:
    return sha256_hex(normalized_path.encode("utf-8"))


def normalize_repo_rel(path: str) -> str:
    text = path.replace("\\", "/").strip()
    while text.startswith("./"):
        text = text[2:]
    return text.lstrip("/")


def resolve_repo_file(repo: Path, rel: str) -> Path | None:
    normalized = normalize_repo_rel(rel)
    if not normalized or ".." in normalized.split("/"):
        return None
    candidate = (repo / normalized).resolve()
    if not inside(candidate, repo):
        return None
    return candidate


def file_content_fingerprint(repo: Path, rel: str) -> tuple[str | None, str]:
    """Return (fingerprint_or_None, status) where status is ok|missing|unreadable."""
    path = resolve_repo_file(repo, rel)
    if path is None or not path.is_file():
        return None, "missing"
    try:
        return sha256_hex(path.read_bytes()), "ok"
    except OSError:
        return None, "unreadable"


def evidence_defaults(row: dict[str, Any]) -> dict[str, Any]:
    """Return a shallow copy with I2 fields backfilled (never deletes keys)."""
    out = dict(row)
    out.setdefault("kind", "source_excerpt")
    out.setdefault("path", "")
    out.setdefault("symbol", "")
    out.setdefault("line_start", None)
    out.setdefault("line_end", None)
    out.setdefault("content_fingerprint", "")
    out.setdefault("path_fingerprint", "")
    out.setdefault("observed", "")
    out.setdefault("supports_claim_ids", [])
    out.setdefault("layer", "unknown")
    out.setdefault("provenance", "investigation")
    out.setdefault("validity", "valid")
    out.setdefault("collected_by", None)
    out.setdefault("collected_at", None)
    out.setdefault("last_integrity_check_at", None)
    out.setdefault("last_verified_at", None)
    out.setdefault("notes", "")
    return out


def state_readme() -> str:
    return (
        "# Deep Analysis State\n\n"
        "<!-- kit:mamdouh-engineering-kit -->\n\n"
        "Machine-readable Project Intelligence v2 knowledge state.\n\n"
        "- JSON files in this directory are the **source of truth**.\n"
        "- Markdown under `docs/deep-analysis/` may be projections; see "
        "`<!-- deep-analysis:projected-from-state -->`.\n"
        "- Managed by `project_state.py`. Do not treat unmarked Markdown as authoritative "
        "when state exists.\n"
    )


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def dump_json(data: dict[str, Any]) -> str:
    return json.dumps(data, indent=2) + "\n"


def quarantine(path: Path) -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dest = path.with_name(f"{path.name}.corrupt.{stamp}")
    os.replace(path, dest)
    return dest


def pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False
    return True


def parse_lock_created_at(raw: str | None) -> datetime | None:
    if not raw:
        return None
    try:
        if raw.endswith("Z"):
            raw = raw[:-1] + "+00:00"
        return datetime.fromisoformat(raw)
    except ValueError:
        return None


def lock_is_stale(meta: dict[str, Any]) -> bool:
    pid = meta.get("pid")
    if isinstance(pid, int) and not pid_alive(pid):
        return True
    created = parse_lock_created_at(meta.get("created_at") if isinstance(meta.get("created_at"), str) else None)
    if created is None:
        return True
    if created.tzinfo is None:
        created = created.replace(tzinfo=timezone.utc)
    age_hours = (datetime.now(timezone.utc) - created.astimezone(timezone.utc)).total_seconds() / 3600.0
    return age_hours > LOCK_TTL_HOURS


def set_run_status(state: Path, status: str) -> None:
    run_path = state / "run.json"
    if not run_path.is_file():
        return
    try:
        data = load_json(run_path)
        if not isinstance(data, dict):
            return
        data["status"] = status
        data["updated_at"] = utc_now()
        write_atomic(run_path, dump_json(data))
    except (OSError, json.JSONDecodeError, TypeError, ValueError):
        return


def lock_wait_enabled() -> bool:
    """Default: wait/retry for live holders. Set PROJECT_STATE_LOCK_WAIT=0 for fail-fast."""
    return os.environ.get("PROJECT_STATE_LOCK_WAIT", "1") != "0"


class WriteLock:
    def __init__(self, state: Path):
        self.state = state
        self.path = state / LOCK_NAME
        self.held = False

    def acquire(self, *, wait: bool | None = None, timeout: float = 30.0) -> None:
        import time

        if wait is None:
            wait = lock_wait_enabled()
        self.state.mkdir(parents=True, exist_ok=True)
        deadline = time.time() + timeout
        while True:
            try:
                fd = os.open(str(self.path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            except FileExistsError:
                stale, meta = self._inspect_existing()
                # Incomplete metadata usually means the winner created the file but has
                # not finished writing lock JSON yet — wait, do not treat as stale.
                if not isinstance(meta.get("pid"), int):
                    if not wait:
                        fail(f"Lock held by another process: {self.path}")
                    if time.time() >= deadline:
                        fail(f"Timed out waiting for lock: {self.path}")
                    time.sleep(0.05)
                    continue
                if stale:
                    set_run_status(self.state, "interrupted")
                    fail(
                        f"Stale lock present at {self.path}. "
                        "Run: project_state.py unlock <repo> --force"
                    )
                if not wait:
                    fail(f"Lock held by another process: {self.path}")
                if time.time() >= deadline:
                    fail(f"Timed out waiting for lock: {self.path}")
                time.sleep(0.05)
                continue
            try:
                meta = {
                    "pid": os.getpid(),
                    "holder": "project_state",
                    "created_at": utc_now(),
                    "hostname": os.uname().nodename if hasattr(os, "uname") else "",
                }
                with os.fdopen(fd, "w", encoding="utf-8") as handle:
                    handle.write(json.dumps(meta, indent=2) + "\n")
                    handle.flush()
                    os.fsync(handle.fileno())
                self.held = True
                set_run_status(self.state, "running")
                return
            except BaseException:
                try:
                    os.close(fd)
                except OSError:
                    pass
                if self.path.exists():
                    self.path.unlink(missing_ok=True)
                raise

    def _inspect_existing(self) -> tuple[bool, dict[str, Any]]:
        import time

        meta: dict[str, Any] = {}
        # Brief retry: winner may have O_EXCL-created the file before writing JSON metadata.
        for _ in range(10):
            try:
                raw = self.path.read_text(encoding="utf-8").strip()
                if raw:
                    loaded = json.loads(raw)
                    if isinstance(loaded, dict) and "pid" in loaded:
                        meta = loaded
                        break
            except (OSError, json.JSONDecodeError):
                pass
            time.sleep(0.05)
        else:
            try:
                loaded = load_json(self.path)
                if isinstance(loaded, dict):
                    meta = loaded
            except (OSError, json.JSONDecodeError):
                meta = {}
        return lock_is_stale(meta), meta

    def release(self) -> None:
        if not self.held:
            return
        try:
            if self.path.exists():
                self.path.unlink()
        finally:
            self.held = False
            set_run_status(self.state, "idle")

    def __enter__(self) -> WriteLock:
        self.acquire()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.release()


def validate_store_payload(name: str, data: Any) -> str | None:
    if not isinstance(data, dict):
        return f"{name}: root must be object"
    if data.get("schema_version") != SCHEMA_VERSION:
        return f"{name}: schema_version must be {SCHEMA_VERSION}"
    if name == "claims.json":
        if not isinstance(data.get("claims"), list):
            return f"{name}: claims must be array"
    elif name == "evidence.json":
        if not isinstance(data.get("evidence"), list):
            return f"{name}: evidence must be array"
    elif name == "claim_deps.json":
        if not isinstance(data.get("deps"), list):
            return f"{name}: deps must be array"
    elif name == "fingerprints.json":
        if not isinstance(data.get("files"), dict):
            return f"{name}: files must be object"
    elif name == "id_sequences.json":
        sequences = data.get("sequences")
        if not isinstance(sequences, dict):
            return f"{name}: sequences must be object"
        for kind in SEQUENCE_KINDS:
            if kind not in sequences:
                return f"{name}: sequences missing {kind}"
            value = sequences[kind]
            if type(value) is not int or value < 0:
                return f"{name}: sequences.{kind} must be non-negative int"
    elif name == "run.json":
        if data.get("status") not in {"idle", "running", "interrupted", "corrupt"}:
            return f"{name}: invalid status"
    elif name == "aliases.json":
        if "aliases" not in data or not isinstance(data["aliases"], dict):
            return f"{name}: aliases must be object"
    elif name == "verifications.json":
        if not isinstance(data.get("decisions"), list):
            return f"{name}: decisions must be array"
        for index, decision in enumerate(data.get("decisions") or []):
            if not isinstance(decision, dict):
                return f"{name}: decisions[{index}] must be object"
            if decision.get("result") not in VER_RESULTS:
                return f"{name}: decisions[{index}] invalid result"
            if not isinstance(decision.get("claim_id"), str):
                return f"{name}: decisions[{index}] claim_id required"
            if not isinstance(decision.get("reinspected_paths"), list):
                return f"{name}: decisions[{index}] reinspected_paths must be array"
            if not isinstance(decision.get("allowlist_paths"), list):
                return f"{name}: decisions[{index}] allowlist_paths must be array"
            if decision.get("forbidden_paths_respected") is not True:
                return f"{name}: decisions[{index}] forbidden_paths_respected must be true"
            if decision.get("result") in VERIFIED_LIKE | {"rejected", "conflicted"}:
                if not decision.get("reinspected_paths"):
                    return f"{name}: decisions[{index}] reinspected_paths must be non-empty"
    if name == "claims.json":
        for index, claim in enumerate(data.get("claims") or []):
            if not isinstance(claim, dict):
                return f"{name}: claims[{index}] must be object"
            if claim.get("category") not in CATEGORIES:
                return f"{name}: claims[{index}] invalid category"
            if claim.get("source_type") not in SOURCE_TYPES:
                return f"{name}: claims[{index}] invalid source_type"
            if claim.get("confidence") not in CONFIDENCES:
                return f"{name}: claims[{index}] invalid confidence"
            if claim.get("verification_status") not in VERIFICATION_STATUSES:
                return f"{name}: claims[{index}] invalid verification_status"
            if claim.get("freshness") not in FRESHNESSES:
                return f"{name}: claims[{index}] invalid freshness"
            if not isinstance(claim.get("evidence_ids"), list):
                return f"{name}: claims[{index}] evidence_ids must be array"
            if not isinstance(claim.get("dependencies"), list):
                return f"{name}: claims[{index}] dependencies must be array"
    if name == "evidence.json":
        for index, row in enumerate(data.get("evidence") or []):
            if not isinstance(row, dict):
                return f"{name}: evidence[{index}] must be object"
            if not isinstance(row.get("id"), str):
                return f"{name}: evidence[{index}] id required"
            kind = row.get("kind")
            if kind is not None and kind not in EVIDENCE_KINDS:
                return f"{name}: evidence[{index}] invalid kind"
            validity = row.get("validity")
            if validity is not None and validity not in EVIDENCE_VALIDITY:
                return f"{name}: evidence[{index}] invalid validity"
            layer = row.get("layer")
            if layer is not None and layer not in EVIDENCE_LAYERS:
                return f"{name}: evidence[{index}] invalid layer"
            provenance = row.get("provenance")
            if provenance is not None and provenance not in EVIDENCE_PROVENANCE:
                return f"{name}: evidence[{index}] invalid provenance"
            if "supports_claim_ids" in row and not isinstance(row.get("supports_claim_ids"), list):
                return f"{name}: evidence[{index}] supports_claim_ids must be array"
    return None


def validate_state(repo: Path, state: Path, *, quarantine_bad: bool = True) -> list[str]:
    errors: list[str] = []
    for name in STORE_FILES:
        path = state / name
        if not path.is_file():
            errors.append(f"missing {name}")
            continue
        try:
            data = load_json(path)
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{name}: invalid JSON ({exc})")
            if quarantine_bad and path.is_file():
                q = quarantine(path)
                errors.append(f"quarantined to {q.name}")
            continue
        err = validate_store_payload(name, data)
        if err:
            errors.append(err)
            if quarantine_bad and path.is_file():
                q = quarantine(path)
                errors.append(f"quarantined to {q.name}")
    if errors:
        set_run_status(state, "corrupt")
    return errors


def init_state(repo: Path, state: Path) -> None:
    ensure_state_path(repo, state)
    if state.exists() and state.is_symlink():
        ensure_state_path(repo, state)
    state.mkdir(parents=True, exist_ok=True)
    # Reject if resolved path escaped (symlink race)
    ensure_state_path(repo, state)
    with WriteLock(state):
        payloads = {
            "run.json": empty_run(),
            "id_sequences.json": empty_sequences(),
            "claims.json": empty_claims(),
            "evidence.json": empty_evidence(),
            "claim_deps.json": empty_deps(),
            "fingerprints.json": empty_fingerprints(),
            "aliases.json": empty_aliases(),
            "verifications.json": empty_verifications(),
        }
        for name, payload in payloads.items():
            path = state / name
            if path.exists():
                continue
            write_atomic(path, dump_json(payload))
        readme = state / "README.md"
        if not readme.exists():
            write_atomic(readme, state_readme())
        set_run_status(state, "idle")
    # Additive intelligence indexes (outside lock to avoid importing cycles on empty templates).
    try:
        from intelligence_index import ensure_index_files  # type: ignore

        ensure_index_files(state)
    except ImportError:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from intelligence_index import ensure_index_files

        ensure_index_files(state)
    print(f"Initialized state at {state}")


def existing_ids(state: Path, kind: str) -> set[str]:
    store_map = {
        "CLM": ("claims.json", "claims"),
        "EVD": ("evidence.json", "evidence"),
        "INV": ("investigations.json", "tasks"),
        "APR": ("approvals.json", "decisions"),
        "EXE": ("executions.json", "executions"),
        "VER": ("verifications.json", "decisions"),
        "REQ": ("benchmark/requirements.json", "requirements"),
        "SNP": ("coverage_snapshots.json", "snapshots"),
    }
    rel, key = store_map[kind]
    path = state / rel
    if not path.is_file():
        return set()
    try:
        data = load_json(path)
    except (OSError, json.JSONDecodeError):
        return set()
    items = data.get(key) if isinstance(data, dict) else None
    if not isinstance(items, list):
        return set()
    return {item["id"] for item in items if isinstance(item, dict) and isinstance(item.get("id"), str)}


def allocate_id(state: Path, kind: str) -> str:
    if kind not in SEQUENCE_KINDS:
        fail(f"Unknown id kind: {kind}")
    with WriteLock(state):
        seq_path = state / "id_sequences.json"
        try:
            seq = load_json(seq_path)
        except (OSError, json.JSONDecodeError) as exc:
            fail(f"Cannot read id_sequences.json: {exc}")
        err = validate_store_payload("id_sequences.json", seq)
        if err:
            fail(err)
        used = existing_ids(state, kind)
        n = int(seq["sequences"][kind])
        while True:
            n += 1
            candidate = f"{kind}-{n:04d}"
            if candidate not in used:
                break
        seq["sequences"][kind] = n
        seq["updated_at"] = utc_now()
        write_atomic(seq_path, dump_json(seq))
        return candidate


def add_claim(
    repo: Path,
    state: Path,
    *,
    title: str,
    description: str,
    category: str,
    module: str,
    source_type: str = "implementation",
    confidence: str = "low",
) -> str:
    if category not in CATEGORIES:
        fail(f"Invalid category: {category}")
    if source_type not in SOURCE_TYPES:
        fail(f"Invalid source_type: {source_type}")
    if confidence not in CONFIDENCES:
        fail(f"Invalid confidence: {confidence}")
    with WriteLock(state):
        seq_path = state / "id_sequences.json"
        claims_path = state / "claims.json"
        try:
            seq = load_json(seq_path)
            claims_doc = load_json(claims_path)
        except (OSError, json.JSONDecodeError) as exc:
            fail(f"Cannot read state: {exc}")
        for label, payload in (("id_sequences.json", seq), ("claims.json", claims_doc)):
            err = validate_store_payload(label, payload)
            if err:
                fail(err)
        used = {c["id"] for c in claims_doc["claims"] if isinstance(c, dict) and "id" in c}
        n = int(seq["sequences"]["CLM"])
        while True:
            n += 1
            claim_id = f"CLM-{n:04d}"
            if claim_id not in used:
                break
        seq["sequences"]["CLM"] = n
        seq["updated_at"] = utc_now()
        run_id = None
        run_path = state / "run.json"
        if run_path.is_file():
            try:
                run_doc = load_json(run_path)
                if isinstance(run_doc, dict):
                    run_id = run_doc.get("run_id")
            except (OSError, json.JSONDecodeError):
                pass
        claim = {
            "id": claim_id,
            "title": title,
            "description": description,
            "category": category,
            "module": module,
            "source_type": source_type,
            "evidence_ids": [],
            "confidence": confidence,
            "verification_status": "unverified",
            "freshness": "fresh",
            "source_fingerprint": "",
            "dependencies": [],
            "last_verified_at": None,
            "notes": "",
            "legacy_labels": {},
            "origin": {"run_id": run_id, "role": None, "benchmark_req_id": None},
        }
        claims_doc["claims"].append(claim)
        claims_doc["updated_at"] = utc_now()
        write_atomic(seq_path, dump_json(seq))
        write_atomic(claims_path, dump_json(claims_doc))
        return claim_id


def _upsert_claim_deps(
    deps_doc: dict[str, Any],
    *,
    claim_id: str,
    evidence_id: str,
    path: str,
    symbol: str,
) -> None:
    deps = deps_doc.setdefault("deps", [])
    row = None
    for item in deps:
        if isinstance(item, dict) and item.get("claim_id") == claim_id:
            row = item
            break
    if row is None:
        row = {"claim_id": claim_id, "evidence_ids": [], "paths": [], "symbols": []}
        deps.append(row)
    eids = row.setdefault("evidence_ids", [])
    paths = row.setdefault("paths", [])
    symbols = row.setdefault("symbols", [])
    if evidence_id not in eids:
        eids.append(evidence_id)
    if path and path not in paths:
        paths.append(path)
    if symbol and symbol not in symbols:
        symbols.append(symbol)


def add_evidence(
    repo: Path,
    state: Path,
    *,
    path: str,
    supports_claim_ids: list[str],
    kind: str = "source_excerpt",
    symbol: str = "",
    observed: str = "",
    layer: str = "unknown",
    provenance: str = "investigation",
    line_start: int | None = None,
    line_end: int | None = None,
    collected_by: str | None = None,
    notes: str = "",
) -> str:
    if kind not in EVIDENCE_KINDS:
        fail(f"Invalid evidence kind: {kind}")
    if layer not in EVIDENCE_LAYERS:
        fail(f"Invalid layer: {layer}")
    if provenance not in EVIDENCE_PROVENANCE:
        fail(f"Invalid provenance: {provenance}")
    normalized = normalize_repo_rel(path)
    if not normalized:
        fail("Evidence path is required")
    fp, status = file_content_fingerprint(repo, normalized)
    if status == "missing":
        fail(f"Evidence path missing or outside repo: {normalized}")
    if status == "unreadable" or fp is None:
        fail(f"Evidence path unreadable: {normalized}")
    claim_ids = [c for c in supports_claim_ids if c]
    with WriteLock(state):
        seq_path = state / "id_sequences.json"
        evidence_path = state / "evidence.json"
        claims_path = state / "claims.json"
        deps_path = state / "claim_deps.json"
        try:
            seq = load_json(seq_path)
            evidence_doc = load_json(evidence_path)
            claims_doc = load_json(claims_path)
            deps_doc = load_json(deps_path)
        except (OSError, json.JSONDecodeError) as exc:
            fail(f"Cannot read state: {exc}")
        for label, payload in (
            ("id_sequences.json", seq),
            ("evidence.json", evidence_doc),
            ("claims.json", claims_doc),
            ("claim_deps.json", deps_doc),
        ):
            err = validate_store_payload(label, payload)
            if err:
                fail(err)
        known_claims = {
            c["id"] for c in claims_doc.get("claims", []) if isinstance(c, dict) and "id" in c
        }
        for cid in claim_ids:
            if cid not in known_claims:
                fail(f"Unknown claim id: {cid}")
        used = {
            e["id"] for e in evidence_doc.get("evidence", []) if isinstance(e, dict) and "id" in e
        }
        n = int(seq["sequences"]["EVD"])
        while True:
            n += 1
            evidence_id = f"EVD-{n:04d}"
            if evidence_id not in used:
                break
        seq["sequences"]["EVD"] = n
        seq["updated_at"] = utc_now()
        now = utc_now()
        row = {
            "id": evidence_id,
            "kind": kind,
            "path": normalized,
            "symbol": symbol or "",
            "line_start": line_start,
            "line_end": line_end,
            "content_fingerprint": fp,
            "path_fingerprint": sha256_path_string(normalized),
            "observed": observed,
            "supports_claim_ids": list(claim_ids),
            "layer": layer,
            "provenance": provenance,
            "validity": "valid",
            "collected_by": collected_by,
            "collected_at": now,
            "last_integrity_check_at": now,
            "last_verified_at": None,
            "notes": notes,
        }
        evidence_doc.setdefault("evidence", []).append(row)
        evidence_doc["updated_at"] = now
        for cid in claim_ids:
            for claim in claims_doc.get("claims", []):
                if isinstance(claim, dict) and claim.get("id") == cid:
                    eids = claim.setdefault("evidence_ids", [])
                    if evidence_id not in eids:
                        eids.append(evidence_id)
            _upsert_claim_deps(
                deps_doc,
                claim_id=cid,
                evidence_id=evidence_id,
                path=normalized,
                symbol=symbol or "",
            )
        deps_doc["updated_at"] = now
        claims_doc["updated_at"] = now
        write_atomic(seq_path, dump_json(seq))
        write_atomic(evidence_path, dump_json(evidence_doc))
        write_atomic(claims_path, dump_json(claims_doc))
        write_atomic(deps_path, dump_json(deps_doc))
        return evidence_id


def check_freshness(
    repo: Path,
    state: Path,
    *,
    write_report: bool = False,
    sync_checkpoint: bool = False,
    full_audit: bool = False,
) -> dict[str, Any]:
    if sync_checkpoint:
        sync_fingerprints(repo, state)
    with WriteLock(state):
        try:
            evidence_doc = load_json(state / "evidence.json")
            claims_doc = load_json(state / "claims.json")
            deps_doc = load_json(state / "claim_deps.json")
        except (OSError, json.JSONDecodeError) as exc:
            fail(f"Cannot read state: {exc}")
        for label, payload in (
            ("evidence.json", evidence_doc),
            ("claims.json", claims_doc),
            ("claim_deps.json", deps_doc),
        ):
            err = validate_store_payload(label, payload)
            if err:
                fail(err)

        now = utc_now()
        affected_claim_ids: set[str] = set()
        path_events: dict[str, str] = {}  # path -> missing|changed
        evidence_updates: list[dict[str, Any]] = []
        transitive_paths: set[str] = set()
        needs_revalidation_paths: set[str] = set()

        for row in evidence_doc.get("evidence", []):
            if not isinstance(row, dict):
                continue
            # Backfill defaults in place without dropping unknown keys.
            for key, value in evidence_defaults(row).items():
                row.setdefault(key, value)
            rel = normalize_repo_rel(str(row.get("path") or ""))
            if not rel:
                continue
            fp, status = file_content_fingerprint(repo, rel)
            prev = row.get("content_fingerprint") or ""
            if status == "missing":
                row["validity"] = "path_missing"
                path_events[rel] = "missing"
                evidence_updates.append({"id": row.get("id"), "validity": "path_missing", "path": rel})
            elif status == "unreadable":
                row["validity"] = "integrity_failed"
                path_events[rel] = "changed"
                evidence_updates.append(
                    {"id": row.get("id"), "validity": "integrity_failed", "path": rel}
                )
            elif fp != prev:
                row["validity"] = "content_changed"
                path_events[rel] = "changed"
                evidence_updates.append(
                    {"id": row.get("id"), "validity": "content_changed", "path": rel}
                )
            else:
                row["validity"] = "valid"
                row["last_integrity_check_at"] = now
            if row["validity"] != "valid":
                for cid in row.get("supports_claim_ids") or []:
                    if isinstance(cid, str):
                        affected_claim_ids.add(cid)

        # Transitive dependency invalidation via call_graph / sql_index when present.
        if path_events:
            try:
                sys.path.insert(0, str(Path(__file__).resolve().parent))
                from intelligence_index import dependents_of_path

                transitive_paths = dependents_of_path(state, set(path_events.keys()))
            except Exception:
                # Incomplete graph → mark changed paths for revalidation, never silent retain.
                transitive_paths = set(path_events.keys())
                needs_revalidation_paths = set(path_events.keys())

            for dep in deps_doc.get("deps", []):
                if not isinstance(dep, dict):
                    continue
                dep_paths = {
                    normalize_repo_rel(p) for p in (dep.get("paths") or []) if isinstance(p, str)
                }
                if dep_paths & transitive_paths:
                    cid = dep.get("claim_id")
                    if isinstance(cid, str):
                        affected_claim_ids.add(cid)

            for row in evidence_doc.get("evidence", []):
                if not isinstance(row, dict):
                    continue
                rel = normalize_repo_rel(str(row.get("path") or ""))
                if rel in transitive_paths and rel not in path_events:
                    # Dependent path may still match fingerprint but behavior may have changed.
                    row["validity"] = "needs_revalidation"
                    row["notes"] = (row.get("notes") or "") + " transitive dependency changed"
                    evidence_updates.append(
                        {"id": row.get("id"), "validity": "needs_revalidation", "path": rel}
                    )
                    for cid in row.get("supports_claim_ids") or []:
                        if isinstance(cid, str):
                            affected_claim_ids.add(cid)

        # claim_deps path intersection (direct)
        for dep in deps_doc.get("deps", []):
            if not isinstance(dep, dict):
                continue
            dep_paths = {normalize_repo_rel(p) for p in (dep.get("paths") or []) if isinstance(p, str)}
            if dep_paths & set(path_events.keys()):
                cid = dep.get("claim_id")
                if isinstance(cid, str):
                    affected_claim_ids.add(cid)
            for eid in dep.get("evidence_ids") or []:
                for row in evidence_doc.get("evidence", []):
                    if (
                        isinstance(row, dict)
                        and row.get("id") == eid
                        and row.get("validity") != "valid"
                    ):
                        cid = dep.get("claim_id")
                        if isinstance(cid, str):
                            affected_claim_ids.add(cid)

        # claims.evidence_ids referencing affected evidence
        affected_evidence_ids = {
            u["id"] for u in evidence_updates if u.get("id")
        }
        for claim in claims_doc.get("claims", []):
            if not isinstance(claim, dict):
                continue
            for eid in claim.get("evidence_ids") or []:
                if eid in affected_evidence_ids:
                    affected_claim_ids.add(claim["id"])

        if full_audit:
            for claim in claims_doc.get("claims", []):
                if isinstance(claim, dict) and isinstance(claim.get("id"), str):
                    affected_claim_ids.add(claim["id"])
            for row in evidence_doc.get("evidence", []):
                if isinstance(row, dict) and row.get("validity") == "valid":
                    row["validity"] = "needs_revalidation"
                    evidence_updates.append(
                        {
                            "id": row.get("id"),
                            "validity": "needs_revalidation",
                            "path": row.get("path"),
                            "reason": "full_audit",
                        }
                    )

        claim_changes: list[dict[str, Any]] = []
        for claim in claims_doc.get("claims", []):
            if not isinstance(claim, dict):
                continue
            cid = claim.get("id")
            if cid not in affected_claim_ids:
                continue
            before_status = claim.get("verification_status")
            before_fresh = claim.get("freshness")
            # Determine if any linked path is missing
            linked_missing = False
            for row in evidence_doc.get("evidence", []):
                if not isinstance(row, dict):
                    continue
                if cid in (row.get("supports_claim_ids") or []) and row.get("validity") == "path_missing":
                    linked_missing = True
                    break
            if not linked_missing:
                for dep in deps_doc.get("deps", []):
                    if isinstance(dep, dict) and dep.get("claim_id") == cid:
                        for p in dep.get("paths") or []:
                            if path_events.get(normalize_repo_rel(str(p))) == "missing":
                                linked_missing = True
                                break

            if before_status in VERIFIED_LIKE or full_audit:
                # Stale means re-verification required — never auto-reject.
                claim["verification_status"] = "stale"
                claim["freshness"] = "stale"
            elif linked_missing:
                claim["freshness"] = "stale"
            elif before_fresh == "fresh":
                claim["freshness"] = "possibly_stale"
            else:
                claim["freshness"] = "stale"
            claim["needs_revalidation"] = True

            claim_changes.append(
                {
                    "id": cid,
                    "verification_status": claim.get("verification_status"),
                    "freshness": claim.get("freshness"),
                    "before_verification_status": before_status,
                    "before_freshness": before_fresh,
                }
            )

        evidence_doc["updated_at"] = now
        claims_doc["updated_at"] = now
        write_atomic(state / "evidence.json", dump_json(evidence_doc))
        write_atomic(state / "claims.json", dump_json(claims_doc))

        report = {
            "schema_version": SCHEMA_VERSION,
            "checked_at": now,
            "path_events": path_events,
            "transitive_paths": sorted(transitive_paths),
            "needs_revalidation_paths": sorted(needs_revalidation_paths),
            "full_audit": full_audit,
            "evidence_updates": evidence_updates,
            "affected_claim_ids": sorted(affected_claim_ids),
            "claim_changes": claim_changes,
            "candidate_moves": [],  # rename heuristic OFF by default
        }
        if write_report:
            write_atomic(state / "freshness_report.json", dump_json(report))
        return report


def find_valid_evidence(
    state: Path,
    *,
    path: str = "",
    symbol: str = "",
) -> list[dict[str, Any]]:
    """Return evidence rows that are validity=valid for path/symbol reuse."""
    try:
        evidence_doc = load_json(state / "evidence.json")
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"Cannot read evidence.json: {exc}")
    rel = normalize_repo_rel(path) if path else ""
    sym = symbol.strip()
    matches: list[dict[str, Any]] = []
    for row in evidence_doc.get("evidence", []):
        if not isinstance(row, dict):
            continue
        if row.get("validity") != "valid":
            continue
        if rel and normalize_repo_rel(str(row.get("path") or "")) != rel:
            continue
        if sym and str(row.get("symbol") or "") != sym:
            continue
        matches.append(row)
    return matches


def record_run_metrics(repo: Path, state: Path, metrics: dict[str, Any]) -> None:
    ensure_state_path(repo, state, must_exist=True)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from intelligence_index import append_run_metrics

    append_run_metrics(repo, metrics)


def doc_lock_path(state: Path, module: str) -> Path:
    safe = re.sub(r"[^\w.-]+", "_", module.strip()) or "module"
    lock_dir = state / "doc_locks"
    lock_dir.mkdir(parents=True, exist_ok=True)
    return lock_dir / f"{safe}.lock"


def acquire_doc_lock(state: Path, module: str) -> Path:
    path = doc_lock_path(state, module)
    if path.exists():
        fail(f"Documentation lock held for module {module}: {path}")
    write_atomic(path, json.dumps({"module": module, "acquired_at": utc_now()}) + "\n")
    return path


def release_doc_lock(state: Path, module: str) -> None:
    path = doc_lock_path(state, module)
    if path.exists():
        path.unlink()


def path_is_forbidden(rel: str) -> bool:
    normalized = normalize_repo_rel(rel)
    forbidden_set = {normalize_repo_rel(p) for p in DEFAULT_FORBIDDEN_REL}
    forbidden_set.update(
        {
            "benchmark/requirements.json",
            "benchmark/reconciliation.json",
            "investigator_notes.md",
            "investigator_conclusions.md",
            "docs/deep-analysis/state/benchmark/requirements.json",
            "docs/deep-analysis/state/benchmark/reconciliation.json",
            "docs/deep-analysis/state/investigator_notes.md",
            "docs/deep-analysis/state/investigator_conclusions.md",
        }
    )
    return normalized in forbidden_set


def record_verification(
    repo: Path,
    state: Path,
    *,
    claim_id: str,
    result: str,
    rationale: str,
    reinspected_paths: list[str],
    allowlist_paths: list[str] | None = None,
    checks: dict[str, Any] | None = None,
    investigation_id: str | None = None,
    execution_id: str | None = None,
    verifier_run_id: str | None = None,
    forbidden_paths_respected: bool = True,
) -> str:
    if result not in VER_RESULTS:
        fail(f"Invalid verification result (stale is freshness-only): {result}")
    if not forbidden_paths_respected:
        fail("forbidden_paths_respected must be true to record verification")
    paths = [normalize_repo_rel(p) for p in reinspected_paths if p]
    if result in VERIFIED_LIKE | {"rejected", "conflicted"} and not paths:
        fail("reinspected_paths must be non-empty for this result")
    allowlist = [normalize_repo_rel(p) for p in (allowlist_paths or paths) if p]
    for rel in paths + allowlist:
        if path_is_forbidden(rel):
            fail(f"Forbidden path not allowed in verification: {rel}")
    # Structural gate: verified/partial require live readable sources
    if result in VERIFIED_LIKE:
        for rel in paths:
            fp, status = file_content_fingerprint(repo, rel)
            if status != "ok" or fp is None:
                fail(f"Cannot {result}: reinspected path missing/unreadable: {rel}")
    check_obj = checks or {
        "sources_exist": result in VERIFIED_LIKE,
        "sources_support_claim": result in VERIFIED_LIKE,
        "execution_path_complete": False,
        "missing_branches": False,
        "contradictions_found": result == "conflicted",
        "inference_only": False,
        "evidence_fresh": result in VERIFIED_LIKE,
        "source_version_match": "unknown",
    }
    if result in VERIFIED_LIKE:
        # Override structural flags that Python can prove
        check_obj = dict(check_obj)
        check_obj["sources_exist"] = True
    with WriteLock(state):
        seq_path = state / "id_sequences.json"
        claims_path = state / "claims.json"
        ver_path = state / "verifications.json"
        evidence_path = state / "evidence.json"
        if not ver_path.is_file():
            fail("verifications.json missing; run migrate-i2")
        try:
            seq = load_json(seq_path)
            claims_doc = load_json(claims_path)
            ver_doc = load_json(ver_path)
            evidence_doc = load_json(evidence_path)
        except (OSError, json.JSONDecodeError) as exc:
            fail(f"Cannot read state: {exc}")
        for label, payload in (
            ("id_sequences.json", seq),
            ("claims.json", claims_doc),
            ("verifications.json", ver_doc),
            ("evidence.json", evidence_doc),
        ):
            # Empty decisions ok; validate shape for append
            if label == "verifications.json":
                if not isinstance(payload, dict) or payload.get("schema_version") != SCHEMA_VERSION:
                    fail("verifications.json: invalid schema")
                if not isinstance(payload.get("decisions"), list):
                    fail("verifications.json: decisions must be array")
            else:
                err = validate_store_payload(label, payload)
                if err:
                    fail(err)
        claim = None
        for item in claims_doc.get("claims", []):
            if isinstance(item, dict) and item.get("id") == claim_id:
                claim = item
                break
        if claim is None:
            fail(f"Unknown claim id: {claim_id}")
        if result in VERIFIED_LIKE:
            for row in evidence_doc.get("evidence", []):
                if not isinstance(row, dict):
                    continue
                linked = claim_id in (row.get("supports_claim_ids") or []) or row.get("id") in (
                    claim.get("evidence_ids") or []
                )
                if not linked:
                    continue
                rel = normalize_repo_rel(str(row.get("path") or ""))
                if not rel or rel not in paths:
                    continue
                stored = row.get("content_fingerprint") or ""
                live, status = file_content_fingerprint(repo, rel)
                if status != "ok" or live is None:
                    fail(f"Cannot {result}: linked evidence path missing: {rel}")
                if stored and live != stored:
                    fail(
                        f"Cannot {result}: linked evidence fingerprint stale for {rel}; "
                        "run check-freshness and re-collect evidence"
                    )
        used = {
            d["id"]
            for d in ver_doc.get("decisions", [])
            if isinstance(d, dict) and isinstance(d.get("id"), str)
        }
        n = int(seq["sequences"]["VER"])
        while True:
            n += 1
            ver_id = f"VER-{n:04d}"
            if ver_id not in used:
                break
        seq["sequences"]["VER"] = n
        seq["updated_at"] = utc_now()
        now = utc_now()
        decision = {
            "id": ver_id,
            "claim_id": claim_id,
            "investigation_id": investigation_id,
            "execution_id": execution_id,
            "result": result,
            "checks": check_obj,
            "reinspected_paths": paths,
            "allowlist_paths": allowlist,
            "forbidden_paths_respected": True,
            "rationale": rationale,
            "verifier_run_id": verifier_run_id,
            "decided_at": now,
        }
        # Structural validate before append
        err = validate_store_payload(
            "verifications.json",
            {"schema_version": SCHEMA_VERSION, "decisions": [decision]},
        )
        if err:
            fail(err)
        ver_doc.setdefault("decisions", []).append(decision)
        ver_doc["updated_at"] = now

        # Apply claim status — only this path may set verified/partial/rejected/conflicted
        claim["verification_status"] = result
        if result in VERIFIED_LIKE:
            claim["freshness"] = "fresh"
            claim["last_verified_at"] = now
            if result == "verified" and all(
                bool(check_obj.get(k))
                for k in (
                    "sources_exist",
                    "sources_support_claim",
                )
            ):
                if claim.get("confidence") == "low":
                    claim["confidence"] = "medium"
        elif result == "unverified":
            pass
        # rejected/conflicted: do not clear evidence_ids
        for row in evidence_doc.get("evidence", []):
            if not isinstance(row, dict):
                continue
            if claim_id in (row.get("supports_claim_ids") or []) or row.get("id") in (
                claim.get("evidence_ids") or []
            ):
                row["last_verified_at"] = now
        claims_doc["updated_at"] = now
        evidence_doc["updated_at"] = now
        write_atomic(seq_path, dump_json(seq))
        write_atomic(ver_path, dump_json(ver_doc))
        write_atomic(claims_path, dump_json(claims_doc))
        write_atomic(evidence_path, dump_json(evidence_doc))
        return ver_id


def migrate_i2(repo: Path, state: Path) -> None:
    ensure_state_path(repo, state, must_exist=True)
    with WriteLock(state):
        ver_path = state / "verifications.json"
        created = False
        if not ver_path.is_file():
            write_atomic(ver_path, dump_json(empty_verifications()))
            created = True
        evidence_path = state / "evidence.json"
        backfilled = 0
        if evidence_path.is_file():
            try:
                evidence_doc = load_json(evidence_path)
            except (OSError, json.JSONDecodeError) as exc:
                fail(f"Cannot read evidence.json: {exc}")
            if isinstance(evidence_doc, dict) and isinstance(evidence_doc.get("evidence"), list):
                for row in evidence_doc["evidence"]:
                    if not isinstance(row, dict):
                        continue
                    before = json.dumps(row, sort_keys=True)
                    updated = evidence_defaults(row)
                    row.clear()
                    row.update(updated)
                    if json.dumps(row, sort_keys=True) != before:
                        backfilled += 1
                evidence_doc["updated_at"] = utc_now()
                write_atomic(evidence_path, dump_json(evidence_doc))
        print(
            json.dumps(
                {
                    "verifications_created": created,
                    "evidence_rows_backfilled": backfilled,
                    "state": str(state),
                }
            )
        )


def default_forbidden_paths() -> list[str]:
    return list(DEFAULT_FORBIDDEN_REL)


def write_verifier_pack(repo: Path, state: Path, *, claim_id: str) -> Path:
    ensure_state_path(repo, state, must_exist=True)
    with WriteLock(state):
        try:
            claims_doc = load_json(state / "claims.json")
            evidence_doc = load_json(state / "evidence.json")
        except (OSError, json.JSONDecodeError) as exc:
            fail(f"Cannot read state: {exc}")
        claim = None
        for item in claims_doc.get("claims", []):
            if isinstance(item, dict) and item.get("id") == claim_id:
                claim = item
                break
        if claim is None:
            fail(f"Unknown claim id: {claim_id}")
        evidence_rows = []
        for row in evidence_doc.get("evidence", []):
            if not isinstance(row, dict):
                continue
            if claim_id in (row.get("supports_claim_ids") or []) or row.get("id") in (
                claim.get("evidence_ids") or []
            ):
                evidence_rows.append(row)
        allowlist: list[str] = []
        for row in evidence_rows:
            rel = normalize_repo_rel(str(row.get("path") or ""))
            if rel and rel not in allowlist:
                allowlist.append(rel)
        forbidden = default_forbidden_paths()
        # Never put forbidden paths on the allowlist
        allowlist = [p for p in allowlist if p not in forbidden]
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        pack_name = f"VERPACK-{claim_id}-{stamp}"
        pack_dir = state / "verifier_packs" / pack_name
        # Do not consume VER sequence for pack directories
        pack_dir.mkdir(parents=True, exist_ok=False)
        brief_lines = [
            f"# Verifier pack for {claim_id}",
            "",
            "<!-- kit:mamdouh-engineering-kit -->",
            "",
            "Independent verification brief. Do **not** trust investigator conclusions.",
            "Re-open allowlisted sources. Do not open FORBIDDEN paths.",
            "",
            f"## Claim",
            f"- **id:** {claim_id}",
            f"- **title:** {claim.get('title', '')}",
            f"- **description:** {claim.get('description', '')}",
            f"- **category:** {claim.get('category', '')}",
            f"- **module:** {claim.get('module', '')}",
            f"- **current verification_status:** {claim.get('verification_status', '')}",
            f"- **current freshness:** {claim.get('freshness', '')}",
            "",
            "## Evidence (metadata only — re-inspect sources)",
            "",
        ]
        for row in evidence_rows:
            brief_lines.append(
                f"- {row.get('id')}: path=`{row.get('path')}` symbol=`{row.get('symbol')}` "
                f"lines={row.get('line_start')}-{row.get('line_end')} kind=`{row.get('kind')}` "
                f"fingerprint=`{row.get('content_fingerprint')}`"
            )
            # Omit investigator narrative / observed prose from pack to reduce leakage
        brief_lines.extend(["", "## Allowlist", ""])
        if allowlist:
            brief_lines.extend(f"- {p}" for p in allowlist)
        else:
            brief_lines.append("- (empty)")
        brief_lines.extend(["", "## Forbidden", ""])
        brief_lines.extend(f"- {p}" for p in forbidden)
        brief_lines.extend(
            [
                "",
                "## Isolation limits",
                "",
                "Best-effort process isolation only. See roles/verification.md.",
                "",
            ]
        )
        write_atomic(pack_dir / "brief.md", "\n".join(brief_lines))
        write_atomic(pack_dir / "allowlist.txt", "\n".join(allowlist) + ("\n" if allowlist else ""))
        write_atomic(pack_dir / "forbidden.txt", "\n".join(forbidden) + "\n")
        manifest = {
            "schema_version": SCHEMA_VERSION,
            "pack_name": pack_name,
            "claim_id": claim_id,
            "created_at": utc_now(),
            "allowlist_paths": allowlist,
            "forbidden_paths": forbidden,
            "evidence_ids": [r.get("id") for r in evidence_rows],
            "includes_investigator_observed": False,
            "includes_benchmark_requirements": False,
            "ver_sequence_consumed": False,
        }
        write_atomic(pack_dir / "pack_manifest.json", dump_json(manifest))
        # Ensure pack does not contain forbidden file contents
        for name in ("requirements.json", "reconciliation.json", "investigator_notes.md"):
            if (pack_dir / name).exists():
                fail(f"Pack incorrectly contains forbidden artifact: {name}")
        return pack_dir


def render_claims_markdown(claims_doc: dict[str, Any]) -> str:
    lines = [
        "# Knowledge Claims",
        "",
        PROJECTED_MARKER,
        "",
        "Projected from `docs/deep-analysis/state/claims.json`. JSON is authoritative.",
        "",
        "| Claim ID | Title | Category | Module | Verification | Confidence | Freshness |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for claim in claims_doc.get("claims", []):
        if not isinstance(claim, dict):
            continue
        lines.append(
            "| {id} | {title} | {category} | {module} | {verification_status} | {confidence} | {freshness} |".format(
                id=claim.get("id", ""),
                title=str(claim.get("title", "")).replace("|", "\\|"),
                category=claim.get("category", ""),
                module=claim.get("module", ""),
                verification_status=claim.get("verification_status", ""),
                confidence=claim.get("confidence", ""),
                freshness=claim.get("freshness", ""),
            )
        )
    lines.append("")
    return "\n".join(lines)


def render_evidence_markdown(claims_doc: dict[str, Any], evidence_doc: dict[str, Any]) -> str:
    lines = [
        "# Evidence Registry",
        "",
        PROJECTED_MARKER,
        "",
        "Projected from `docs/deep-analysis/state/evidence.json` and claim links.",
        "",
        "| Evidence ID | Path | Symbol | Supports Claims | Kind |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in evidence_doc.get("evidence", []):
        if not isinstance(row, dict):
            continue
        supports = ", ".join(row.get("supports_claim_ids") or [])
        lines.append(
            "| {id} | {path} | {symbol} | {supports} | {kind} |".format(
                id=row.get("id", ""),
                path=row.get("path", ""),
                symbol=row.get("symbol", ""),
                supports=supports,
                kind=row.get("kind", ""),
            )
        )
    if not evidence_doc.get("evidence"):
        for claim in claims_doc.get("claims", []):
            if isinstance(claim, dict):
                lines.append(
                    f"| — | — | — | {claim.get('id', '')} | (no evidence rows yet) |"
                )
    lines.append("")
    return "\n".join(lines)


def project_markdown(repo: Path, state: Path) -> None:
    deep = deep_analysis_dir(repo)
    with WriteLock(state):
        try:
            claims_doc = load_json(state / "claims.json")
            evidence_doc = load_json(state / "evidence.json")
        except (OSError, json.JSONDecodeError) as exc:
            fail(f"Cannot project from invalid state: {exc}")
        for label, payload in (("claims.json", claims_doc), ("evidence.json", evidence_doc)):
            err = validate_store_payload(label, payload)
            if err:
                fail(err)
        claims_body = render_claims_markdown(claims_doc)
        claims_md = deep / "knowledge-claims.md"
        if claims_md.exists() and MANUAL_MARKER in claims_md.read_text(encoding="utf-8"):
            print(f"Warning: preserved manual {claims_md}", file=sys.stderr)
            side_claims = deep / "knowledge-claims.projected.md"
            write_atomic(side_claims, claims_body)
            print(f"Wrote {side_claims}")
        else:
            write_atomic(claims_md, claims_body)
            print(f"Wrote {claims_md}")

        catalog = deep / "knowledge-catalog.md"
        # never touch catalog
        _ = catalog

        evidence_text = render_evidence_markdown(claims_doc, evidence_doc)
        reg = deep / "evidence-registry.md"
        if not reg.exists():
            write_atomic(reg, evidence_text)
            print(f"Wrote {reg}")
        else:
            existing = reg.read_text(encoding="utf-8")
            if MANUAL_MARKER in existing:
                print(f"Warning: preserved manual {reg}", file=sys.stderr)
                side = deep / "evidence-registry.projected.md"
                write_atomic(side, evidence_text)
                print(f"Wrote {side}")
            elif PROJECTED_MARKER in existing:
                write_atomic(reg, evidence_text)
                print(f"Updated {reg}")
            else:
                print(
                    f"Warning: preserved unmarked {reg}; writing evidence-registry.projected.md",
                    file=sys.stderr,
                )
                side = deep / "evidence-registry.projected.md"
                write_atomic(side, evidence_text)
                print(f"Wrote {side}")


def sync_fingerprints(repo: Path, state: Path) -> None:
    checkpoint = deep_analysis_dir(repo) / ".checkpoint.json"
    with WriteLock(state):
        files: dict[str, Any] = {}
        if checkpoint.is_file():
            try:
                data = load_json(checkpoint)
            except (OSError, json.JSONDecodeError) as exc:
                fail(f"Cannot read checkpoint: {exc}")
            raw_files = data.get("files") if isinstance(data, dict) else None
            if isinstance(raw_files, dict):
                for path_key, meta in raw_files.items():
                    if not isinstance(meta, dict):
                        continue
                    files[path_key] = {
                        "sha256": meta.get("sha256"),
                        "seen_sha256": meta.get("seen_sha256", meta.get("sha256")),
                        "status": meta.get("status"),
                    }
        payload = empty_fingerprints()
        payload["files"] = files
        payload["updated_at"] = utc_now()
        write_atomic(state / "fingerprints.json", dump_json(payload))
        print(f"Synced {len(files)} fingerprint(s) from checkpoint")


def unlock_force(repo: Path, state: Path) -> None:
    ensure_state_path(repo, state, must_exist=True)
    lock = state / LOCK_NAME
    if lock.exists():
        lock.unlink()
        print(f"Warning: force-removed {lock}", file=sys.stderr)
    run_path = state / "run.json"
    run_ok = False
    if run_path.is_file():
        try:
            run_doc = load_json(run_path)
            run_ok = isinstance(run_doc, dict) and validate_store_payload("run.json", run_doc) is None
        except (OSError, json.JSONDecodeError):
            run_ok = False
    if run_ok:
        set_run_status(state, "idle")
    else:
        print("Warning: run.json missing or corrupt; lock cleared without rewriting run status", file=sys.stderr)
    print("Lock cleared")


def repair_store(repo: Path, state: Path, store: str) -> None:
    mapping = {
        "claims": ("claims.json", empty_claims),
        "evidence": ("evidence.json", empty_evidence),
        "claim_deps": ("claim_deps.json", empty_deps),
        "fingerprints": ("fingerprints.json", empty_fingerprints),
        "id_sequences": ("id_sequences.json", empty_sequences),
        "run": ("run.json", empty_run),
        "aliases": ("aliases.json", empty_aliases),
        "verifications": ("verifications.json", empty_verifications),
    }
    if store not in mapping:
        fail(f"Unknown store: {store}")
    name, factory = mapping[store]
    with WriteLock(state):
        path = state / name
        # Do not delete quarantines; only rewrite the live store.
        write_atomic(path, dump_json(factory()))
        print(f"Repaired empty valid {name}; quarantine copies preserved if present")


def cmd_init(args: argparse.Namespace) -> None:
    repo = resolve_repo(args.repo)
    state = parse_output_arg(repo, args.output)
    init_state(repo, state)


def cmd_validate(args: argparse.Namespace) -> None:
    repo = resolve_repo(args.repo)
    state = parse_output_arg(repo, args.output)
    ensure_state_path(repo, state, must_exist=True)
    errors = validate_state(repo, state, quarantine_bad=True)
    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        fail("Validation failed")
    print("State OK")


def cmd_allocate(args: argparse.Namespace) -> None:
    repo = resolve_repo(args.repo)
    state = parse_output_arg(repo, args.output)
    ensure_state_path(repo, state, must_exist=True)
    print(allocate_id(state, args.kind.upper()))


def cmd_add_claim(args: argparse.Namespace) -> None:
    repo = resolve_repo(args.repo)
    state = parse_output_arg(repo, args.output)
    ensure_state_path(repo, state, must_exist=True)
    claim_id = add_claim(
        repo,
        state,
        title=args.title,
        description=args.description,
        category=args.category,
        module=args.module,
        source_type=args.source_type,
        confidence=args.confidence,
    )
    print(claim_id)


def cmd_project(args: argparse.Namespace) -> None:
    repo = resolve_repo(args.repo)
    state = parse_output_arg(repo, args.output)
    ensure_state_path(repo, state, must_exist=True)
    project_markdown(repo, state)


def cmd_sync(args: argparse.Namespace) -> None:
    repo = resolve_repo(args.repo)
    state = parse_output_arg(repo, args.output)
    ensure_state_path(repo, state, must_exist=True)
    sync_fingerprints(repo, state)


def cmd_unlock(args: argparse.Namespace) -> None:
    if not args.force:
        fail("unlock requires --force")
    repo = resolve_repo(args.repo)
    state = parse_output_arg(repo, args.output)
    unlock_force(repo, state)


def cmd_repair(args: argparse.Namespace) -> None:
    if not args.yes:
        fail("repair requires --yes")
    repo = resolve_repo(args.repo)
    state = parse_output_arg(repo, args.output)
    ensure_state_path(repo, state, must_exist=True)
    repair_store(repo, state, args.store)


def cmd_add_evidence(args: argparse.Namespace) -> None:
    repo = resolve_repo(args.repo)
    state = parse_output_arg(repo, args.output)
    ensure_state_path(repo, state, must_exist=True)
    supports = [s.strip() for s in (args.supports or "").split(",") if s.strip()]
    evidence_id = add_evidence(
        repo,
        state,
        path=args.path,
        supports_claim_ids=supports,
        kind=args.kind,
        symbol=args.symbol or "",
        observed=args.observed or "",
        layer=args.layer,
        provenance=args.provenance,
        line_start=args.line_start,
        line_end=args.line_end,
        collected_by=args.collected_by,
        notes=args.notes or "",
    )
    print(evidence_id)


def cmd_check_freshness(args: argparse.Namespace) -> None:
    repo = resolve_repo(args.repo)
    state = parse_output_arg(repo, args.output)
    ensure_state_path(repo, state, must_exist=True)
    report = check_freshness(
        repo,
        state,
        write_report=args.write_report,
        sync_checkpoint=args.sync_checkpoint,
        full_audit=getattr(args, "full_audit", False),
    )
    print(dump_json(report), end="")


def cmd_find_evidence(args: argparse.Namespace) -> None:
    repo = resolve_repo(args.repo)
    state = parse_output_arg(repo, args.output)
    ensure_state_path(repo, state, must_exist=True)
    matches = find_valid_evidence(state, path=args.path or "", symbol=args.symbol or "")
    for row in matches:
        print(row.get("id"))


def cmd_record_metrics(args: argparse.Namespace) -> None:
    repo = resolve_repo(args.repo)
    state = parse_output_arg(repo, args.output)
    ensure_state_path(repo, state, must_exist=True)
    try:
        metrics = json.loads(args.json)
    except json.JSONDecodeError as exc:
        fail(f"Invalid --json: {exc}")
    if not isinstance(metrics, dict):
        fail("--json must be a JSON object")
    record_run_metrics(repo, state, metrics)
    print("metrics recorded")


def cmd_doc_lock(args: argparse.Namespace) -> None:
    repo = resolve_repo(args.repo)
    state = parse_output_arg(repo, args.output)
    ensure_state_path(repo, state, must_exist=True)
    if args.release:
        release_doc_lock(state, args.module)
        print(f"released {args.module}")
    else:
        path = acquire_doc_lock(state, args.module)
        print(str(path))


def cmd_record_verification(args: argparse.Namespace) -> None:
    repo = resolve_repo(args.repo)
    state = parse_output_arg(repo, args.output)
    ensure_state_path(repo, state, must_exist=True)
    paths = [p.strip() for p in (args.reinspected_paths or "").split(",") if p.strip()]
    allow = None
    if args.allowlist_paths:
        allow = [p.strip() for p in args.allowlist_paths.split(",") if p.strip()]
    checks = None
    if args.checks_json:
        try:
            checks = json.loads(args.checks_json)
        except json.JSONDecodeError as exc:
            fail(f"Invalid --checks-json: {exc}")
        if not isinstance(checks, dict):
            fail("--checks-json must be a JSON object")
    ver_id = record_verification(
        repo,
        state,
        claim_id=args.claim,
        result=args.result,
        rationale=args.rationale,
        reinspected_paths=paths,
        allowlist_paths=allow,
        checks=checks,
        investigation_id=args.investigation_id,
        execution_id=args.execution_id,
        verifier_run_id=args.verifier_run_id,
        forbidden_paths_respected=not args.forbidden_not_respected,
    )
    print(ver_id)


def cmd_migrate_i2(args: argparse.Namespace) -> None:
    repo = resolve_repo(args.repo)
    state = parse_output_arg(repo, args.output)
    migrate_i2(repo, state)


def cmd_write_verifier_pack(args: argparse.Namespace) -> None:
    repo = resolve_repo(args.repo)
    state = parse_output_arg(repo, args.output)
    ensure_state_path(repo, state, must_exist=True)
    pack_dir = write_verifier_pack(repo, state, claim_id=args.claim)
    print(str(pack_dir))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Project Intelligence v2 state manager (I1+I2)")
    sub = parser.add_subparsers(dest="command", required=True)

    def add_repo(p: argparse.ArgumentParser) -> None:
        p.add_argument("repo", help="Target repository root")
        p.add_argument(
            "--output",
            default=None,
            help="State directory (must be under <repo>/docs/deep-analysis/)",
        )

    p_init = sub.add_parser("init")
    add_repo(p_init)
    p_init.set_defaults(func=cmd_init)

    p_val = sub.add_parser("validate")
    add_repo(p_val)
    p_val.set_defaults(func=cmd_validate)

    p_alloc = sub.add_parser("allocate")
    add_repo(p_alloc)
    p_alloc.add_argument("kind", help="CLM, EVD, ...")
    p_alloc.set_defaults(func=cmd_allocate)

    p_claim = sub.add_parser("add-claim")
    add_repo(p_claim)
    p_claim.add_argument("--title", required=True)
    p_claim.add_argument("--description", required=True)
    p_claim.add_argument("--category", required=True)
    p_claim.add_argument("--module", required=True)
    p_claim.add_argument("--source-type", default="implementation", dest="source_type")
    p_claim.add_argument("--confidence", default="low")
    p_claim.set_defaults(func=cmd_add_claim)

    p_evd = sub.add_parser("add-evidence")
    add_repo(p_evd)
    p_evd.add_argument("--path", required=True, help="Repo-relative source path")
    p_evd.add_argument("--supports", default="", help="Comma-separated claim IDs")
    p_evd.add_argument("--kind", default="source_excerpt")
    p_evd.add_argument("--symbol", default="")
    p_evd.add_argument("--observed", default="")
    p_evd.add_argument("--layer", default="unknown")
    p_evd.add_argument("--provenance", default="investigation")
    p_evd.add_argument("--line-start", type=int, default=None, dest="line_start")
    p_evd.add_argument("--line-end", type=int, default=None, dest="line_end")
    p_evd.add_argument("--collected-by", default=None, dest="collected_by")
    p_evd.add_argument("--notes", default="")
    p_evd.set_defaults(func=cmd_add_evidence)

    p_fresh = sub.add_parser("check-freshness")
    add_repo(p_fresh)
    p_fresh.add_argument(
        "--write-report",
        action="store_true",
        help="Also write state/freshness_report.json",
    )
    p_fresh.add_argument(
        "--sync-checkpoint",
        action="store_true",
        help="Optionally sync fingerprints from checkpoint first (supplement only)",
    )
    p_fresh.add_argument(
        "--full-audit",
        action="store_true",
        help="Force revalidation of all claims/evidence (bypass incremental reuse)",
    )
    p_fresh.set_defaults(func=cmd_check_freshness)

    p_find = sub.add_parser("find-evidence", help="List valid evidence IDs for path/symbol reuse")
    add_repo(p_find)
    p_find.add_argument("--path", default="")
    p_find.add_argument("--symbol", default="")
    p_find.set_defaults(func=cmd_find_evidence)

    p_metrics = sub.add_parser("record-metrics", help="Append investigation run metrics")
    add_repo(p_metrics)
    p_metrics.add_argument("--json", required=True, help="JSON object of measured counters")
    p_metrics.set_defaults(func=cmd_record_metrics)

    p_dlock = sub.add_parser("doc-lock", help="Acquire/release Module Pack write lock")
    add_repo(p_dlock)
    p_dlock.add_argument("--module", required=True)
    p_dlock.add_argument("--release", action="store_true")
    p_dlock.set_defaults(func=cmd_doc_lock)

    p_ver = sub.add_parser("record-verification")
    add_repo(p_ver)
    p_ver.add_argument("--claim", required=True)
    p_ver.add_argument("--result", required=True, help="verified|partially_verified|unverified|rejected|conflicted")
    p_ver.add_argument("--rationale", required=True)
    p_ver.add_argument("--reinspected-paths", required=True, dest="reinspected_paths")
    p_ver.add_argument("--allowlist-paths", default=None, dest="allowlist_paths")
    p_ver.add_argument("--checks-json", default=None, dest="checks_json")
    p_ver.add_argument("--investigation-id", default=None, dest="investigation_id")
    p_ver.add_argument("--execution-id", default=None, dest="execution_id")
    p_ver.add_argument("--verifier-run-id", default=None, dest="verifier_run_id")
    p_ver.add_argument(
        "--forbidden-not-respected",
        action="store_true",
        help="Refuse path: records require forbidden_paths_respected=true",
    )
    p_ver.set_defaults(func=cmd_record_verification)

    p_mig = sub.add_parser("migrate-i2")
    add_repo(p_mig)
    p_mig.set_defaults(func=cmd_migrate_i2)

    p_pack = sub.add_parser("write-verifier-pack")
    add_repo(p_pack)
    p_pack.add_argument("--claim", required=True)
    p_pack.set_defaults(func=cmd_write_verifier_pack)

    p_proj = sub.add_parser("project")
    add_repo(p_proj)
    p_proj.set_defaults(func=cmd_project)

    p_sync = sub.add_parser("sync-fingerprints")
    add_repo(p_sync)
    p_sync.set_defaults(func=cmd_sync)

    p_unlock = sub.add_parser("unlock")
    add_repo(p_unlock)
    p_unlock.add_argument("--force", action="store_true")
    p_unlock.set_defaults(func=cmd_unlock)

    p_repair = sub.add_parser("repair")
    add_repo(p_repair)
    p_repair.add_argument("--store", required=True)
    p_repair.add_argument("--yes", action="store_true")
    p_repair.set_defaults(func=cmd_repair)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
