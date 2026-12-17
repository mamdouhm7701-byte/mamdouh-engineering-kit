#!/usr/bin/env python3
"""Incremental repository / symbol / call / SQL indexes for DPI (stdlib only).

Extends I1/I2 state under docs/deep-analysis/state/. Never modifies application source.
Unchanged content fingerprints are reused; changed files are re-extracted.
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

SCHEMA_VERSION = "pi-v2.1"

IGNORE_DIRS = {
    ".git",
    "node_modules",
    "bin",
    "obj",
    "dist",
    "build",
    ".vs",
    "coverage",
    ".dart_tool",
    "vendor",
    "__pycache__",
    ".next",
    ".nuxt",
    ".idea",
    ".venv",
    ".pytest_cache",
    "docs",
}

SOURCE_SUFFIXES = {
    ".cs",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".py",
    ".sql",
    ".vue",
    ".go",
    ".java",
    ".kt",
}

MANIFEST_NAMES = {
    "package.json",
    "*.csproj",
    "pom.xml",
    "go.mod",
    "pubspec.yaml",
    "Cargo.toml",
    "pyproject.toml",
    "requirements.txt",
    "*.sln",
}


def fail(message: str, code: int = 1) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(code)


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
    except BaseException:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


def dump_json(data: dict[str, Any]) -> str:
    return json.dumps(data, indent=2) + "\n"


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256_bytes(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str | None:
    try:
        return sha256_bytes(path.read_bytes())
    except OSError:
        return None


def state_dir(repo: Path) -> Path:
    return (repo / "docs" / "deep-analysis" / "state").resolve()


def empty_repo_index() -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "updated_at": utc_now(),
        "repo_revision": None,
        "languages": [],
        "projects": [],
        "files": {},
        "stats": {"total_files": 0, "reindexed": 0, "reused": 0},
    }


def empty_symbol_index() -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "updated_at": utc_now(),
        "symbols": [],
    }


def empty_call_graph() -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "updated_at": utc_now(),
        "edges": [],
    }


def empty_sql_index() -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "updated_at": utc_now(),
        "procedures": [],
        "references": [],
    }


def empty_run_metrics() -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "updated_at": utc_now(),
        "runs": [],
    }


def detect_repo_revision(repo: Path) -> str | None:
    head = repo / ".git" / "HEAD"
    if not head.is_file():
        return None
    try:
        text = head.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    if text.startswith("ref:"):
        ref = text.split(":", 1)[1].strip()
        ref_path = repo / ".git" / ref
        if ref_path.is_file():
            try:
                return ref_path.read_text(encoding="utf-8").strip()[:40]
            except OSError:
                return None
        return ref
    return text[:40]


def walk_source_files(repo: Path) -> list[Path]:
    results: list[Path] = []
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS and not d.startswith(".")]
        root_path = Path(root)
        if "docs" in root_path.relative_to(repo).parts:
            continue
        for name in files:
            path = root_path / name
            if path.suffix.lower() in SOURCE_SUFFIXES or name.endswith((".csproj", ".sln")):
                results.append(path)
    return sorted(results)


def detect_language(path: Path) -> str:
    return {
        ".cs": "csharp",
        ".ts": "typescript",
        ".tsx": "typescript",
        ".js": "javascript",
        ".jsx": "javascript",
        ".py": "python",
        ".sql": "sql",
        ".vue": "vue",
        ".go": "go",
        ".java": "java",
        ".kt": "kotlin",
    }.get(path.suffix.lower(), "unknown")


def find_projects(repo: Path, files: list[Path]) -> list[dict[str, str]]:
    projects: list[dict[str, str]] = []
    seen: set[str] = set()
    for path in files:
        name = path.name.lower()
        if name in {
            "package.json",
            "pom.xml",
            "go.mod",
            "pubspec.yaml",
            "cargo.toml",
            "pyproject.toml",
            "requirements.txt",
        } or name.endswith((".csproj", ".sln")):
            rel = path.parent.relative_to(repo).as_posix() or "."
            if rel not in seen:
                seen.add(rel)
                projects.append({"path": rel, "manifest": path.name})
    return projects


_CS_CLASS = re.compile(r"\b(?:class|interface|record|struct)\s+(\w+)")
_CS_METHOD = re.compile(
    r"(?:public|private|protected|internal)\s+(?:static\s+|async\s+|virtual\s+|override\s+|)*"
    r"[\w<>\[\]]+\s+(\w+)\s*\("
)
_CS_CALL = re.compile(r"\b([A-Z][\w]*)\s*\.\s*([A-Z]\w*)\s*\(")
_TS_FUNC = re.compile(r"(?:export\s+)?(?:async\s+)?function\s+(\w+)|(?:const|let)\s+(\w+)\s*=\s*(?:async\s*)?\(")
_TS_CALL = re.compile(r"\b(\w+)\s*\.\s*(\w+)\s*\(")
_PY_DEF = re.compile(r"^\s*(?:async\s+)?def\s+(\w+)\s*\(", re.M)
_PY_CLASS = re.compile(r"^\s*class\s+(\w+)\s*[\(:]", re.M)
_SQL_PROC = re.compile(
    r"CREATE\s+(?:OR\s+ALTER\s+)?PROC(?:EDURE)?\s+(?:\[?dbo\]?\.)?\[?(\w+)\]?",
    re.I,
)
_SQL_EXEC = re.compile(
    r"(?:EXEC(?:UTE)?|FROM)\s+(?:\[?dbo\]?\.)?\[?(\w+)\]?",
    re.I,
)
_CS_SQL_EXEC = re.compile(
    r"(?:Execute(?:Sql|Reader|NonQuery)?|FromSqlRaw|SqlCommand)\s*\(\s*[\"']([^\"']+)[\"']",
    re.I,
)
_CS_SP_NAME = re.compile(r"(?:CommandText|ProcedureName)\s*=\s*[\"']([^\"']+)[\"']")


def extract_from_file(rel: str, text: str, language: str) -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    """Return (symbols, call_edges, sql_procs, sql_refs)."""
    symbols: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    procs: list[dict[str, Any]] = []
    refs: list[dict[str, Any]] = []

    if language == "csharp":
        for m in _CS_CLASS.finditer(text):
            symbols.append(
                {
                    "id": f"{rel}::{m.group(1)}",
                    "path": rel,
                    "name": m.group(1),
                    "kind": "type",
                    "language": language,
                    "line": text[: m.start()].count("\n") + 1,
                }
            )
        for m in _CS_METHOD.finditer(text):
            name = m.group(1)
            if name in {"if", "while", "for", "switch", "catch", "using", "get", "set"}:
                continue
            symbols.append(
                {
                    "id": f"{rel}::{name}",
                    "path": rel,
                    "name": name,
                    "kind": "method",
                    "language": language,
                    "line": text[: m.start()].count("\n") + 1,
                }
            )
        for m in _CS_CALL.finditer(text):
            edges.append(
                {
                    "from_path": rel,
                    "from_symbol": "",
                    "to_symbol": f"{m.group(1)}.{m.group(2)}",
                    "confidence": "candidate",
                    "kind": "call",
                }
            )
        for m in _CS_SQL_EXEC.finditer(text):
            refs.append(
                {
                    "path": rel,
                    "procedure": m.group(1).split()[0],
                    "confidence": "candidate",
                    "kind": "sql_call",
                }
            )
        for m in _CS_SP_NAME.finditer(text):
            refs.append(
                {
                    "path": rel,
                    "procedure": m.group(1),
                    "confidence": "confirmed",
                    "kind": "sql_call",
                }
            )
    elif language in {"typescript", "javascript"}:
        for m in _TS_FUNC.finditer(text):
            name = m.group(1) or m.group(2)
            if not name:
                continue
            symbols.append(
                {
                    "id": f"{rel}::{name}",
                    "path": rel,
                    "name": name,
                    "kind": "function",
                    "language": language,
                    "line": text[: m.start()].count("\n") + 1,
                }
            )
        for m in _TS_CALL.finditer(text):
            edges.append(
                {
                    "from_path": rel,
                    "from_symbol": "",
                    "to_symbol": f"{m.group(1)}.{m.group(2)}",
                    "confidence": "candidate",
                    "kind": "call",
                }
            )
    elif language == "python":
        for m in _PY_CLASS.finditer(text):
            symbols.append(
                {
                    "id": f"{rel}::{m.group(1)}",
                    "path": rel,
                    "name": m.group(1),
                    "kind": "type",
                    "language": language,
                    "line": text[: m.start()].count("\n") + 1,
                }
            )
        for m in _PY_DEF.finditer(text):
            symbols.append(
                {
                    "id": f"{rel}::{m.group(1)}",
                    "path": rel,
                    "name": m.group(1),
                    "kind": "function",
                    "language": language,
                    "line": text[: m.start()].count("\n") + 1,
                }
            )
    elif language == "sql":
        for m in _SQL_PROC.finditer(text):
            procs.append(
                {
                    "name": m.group(1),
                    "path": rel,
                    "confidence": "confirmed",
                    "line": text[: m.start()].count("\n") + 1,
                }
            )
        for m in _SQL_EXEC.finditer(text):
            name = m.group(1)
            if name.upper() in {"SELECT", "UPDATE", "INSERT", "DELETE", "FROM", "WHERE"}:
                continue
            refs.append(
                {
                    "path": rel,
                    "procedure": name,
                    "confidence": "candidate",
                    "kind": "sql_call",
                }
            )

    return symbols, edges, procs, refs


def ensure_index_files(state: Path) -> None:
    state.mkdir(parents=True, exist_ok=True)
    mapping = {
        "repo_index.json": empty_repo_index,
        "symbol_index.json": empty_symbol_index,
        "call_graph.json": empty_call_graph,
        "sql_index.json": empty_sql_index,
        "run_metrics.json": empty_run_metrics,
    }
    for name, factory in mapping.items():
        path = state / name
        if not path.is_file():
            write_atomic(path, dump_json(factory()))


def update_indexes(repo: Path, *, full: bool = False) -> dict[str, Any]:
    repo = repo.resolve()
    if not repo.is_dir():
        fail(f"Repository does not exist: {repo}")
    state = state_dir(repo)
    ensure_index_files(state)

    prior = empty_repo_index()
    prior_path = state / "repo_index.json"
    if prior_path.is_file() and not full:
        try:
            loaded = load_json(prior_path)
            if isinstance(loaded, dict) and isinstance(loaded.get("files"), dict):
                prior = loaded
        except (OSError, json.JSONDecodeError):
            prior = empty_repo_index()

    files = walk_source_files(repo)
    languages: set[str] = set()
    new_files: dict[str, Any] = {}
    all_symbols: list[dict[str, Any]] = []
    all_edges: list[dict[str, Any]] = []
    all_procs: list[dict[str, Any]] = []
    all_refs: list[dict[str, Any]] = []
    reused = 0
    reindexed = 0

    # Keep prior symbol/edge data keyed by path for reuse
    prior_symbols_by_path: dict[str, list] = {}
    prior_edges_by_path: dict[str, list] = {}
    prior_procs_by_path: dict[str, list] = {}
    prior_refs_by_path: dict[str, list] = {}
    if not full:
        try:
            for sym in load_json(state / "symbol_index.json").get("symbols", []):
                if isinstance(sym, dict):
                    prior_symbols_by_path.setdefault(str(sym.get("path")), []).append(sym)
            for edge in load_json(state / "call_graph.json").get("edges", []):
                if isinstance(edge, dict):
                    prior_edges_by_path.setdefault(str(edge.get("from_path")), []).append(edge)
            sql_doc = load_json(state / "sql_index.json")
            for proc in sql_doc.get("procedures", []):
                if isinstance(proc, dict):
                    prior_procs_by_path.setdefault(str(proc.get("path")), []).append(proc)
            for ref in sql_doc.get("references", []):
                if isinstance(ref, dict):
                    prior_refs_by_path.setdefault(str(ref.get("path")), []).append(ref)
        except (OSError, json.JSONDecodeError, TypeError):
            pass

    for path in files:
        rel = path.relative_to(repo).as_posix()
        fp = sha256_file(path)
        if fp is None:
            continue
        language = detect_language(path)
        if language != "unknown":
            languages.add(language)
        prior_entry = prior.get("files", {}).get(rel) if isinstance(prior.get("files"), dict) else None
        if (
            not full
            and isinstance(prior_entry, dict)
            and prior_entry.get("content_fingerprint") == fp
        ):
            reused += 1
            new_files[rel] = prior_entry
            all_symbols.extend(prior_symbols_by_path.get(rel, []))
            all_edges.extend(prior_edges_by_path.get(rel, []))
            all_procs.extend(prior_procs_by_path.get(rel, []))
            all_refs.extend(prior_refs_by_path.get(rel, []))
            continue

        reindexed += 1
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            text = ""
        symbols, edges, procs, refs = extract_from_file(rel, text, language)
        new_files[rel] = {
            "content_fingerprint": fp,
            "language": language,
            "category": "database" if language == "sql" else "source_code",
            "symbol_count": len(symbols),
            "indexed_at": utc_now(),
        }
        all_symbols.extend(symbols)
        all_edges.extend(edges)
        all_procs.extend(procs)
        all_refs.extend(refs)

    # Orphan procedure candidates: defined in SQL with no confirmed/candidate C# or SQL caller
    caller_names = {str(r.get("procedure", "")).lower() for r in all_refs}
    for proc in all_procs:
        name = str(proc.get("name", ""))
        proc["orphan_candidate"] = name.lower() not in caller_names
        if proc["orphan_candidate"]:
            proc["orphan_caveat"] = (
                "No direct caller found in indexed sources; may still be invoked via "
                "reflection, dynamic SQL, configuration, or external callers."
            )

    projects = find_projects(repo, files)
    repo_index = {
        "schema_version": SCHEMA_VERSION,
        "updated_at": utc_now(),
        "repo_revision": detect_repo_revision(repo),
        "languages": sorted(languages),
        "projects": projects,
        "files": new_files,
        "stats": {
            "total_files": len(new_files),
            "reindexed": reindexed,
            "reused": reused,
        },
    }
    write_atomic(state / "repo_index.json", dump_json(repo_index))
    write_atomic(
        state / "symbol_index.json",
        dump_json(
            {
                "schema_version": SCHEMA_VERSION,
                "updated_at": utc_now(),
                "symbols": all_symbols,
            }
        ),
    )
    write_atomic(
        state / "call_graph.json",
        dump_json(
            {
                "schema_version": SCHEMA_VERSION,
                "updated_at": utc_now(),
                "edges": all_edges,
            }
        ),
    )
    write_atomic(
        state / "sql_index.json",
        dump_json(
            {
                "schema_version": SCHEMA_VERSION,
                "updated_at": utc_now(),
                "procedures": all_procs,
                "references": all_refs,
            }
        ),
    )
    print(
        f"repo_index: total={len(new_files)} reindexed={reindexed} reused={reused} "
        f"symbols={len(all_symbols)} edges={len(all_edges)} procs={len(all_procs)}"
    )
    return repo_index


def dependents_of_path(state: Path, changed_paths: set[str]) -> set[str]:
    """Return paths that may need revalidation given changed file paths (1-hop + same-path)."""
    affected = set(changed_paths)
    try:
        graph = load_json(state / "call_graph.json")
        sql = load_json(state / "sql_index.json")
    except (OSError, json.JSONDecodeError):
        return affected

    # Callers of symbols defined in changed files
    changed_symbol_names: set[str] = set()
    try:
        for sym in load_json(state / "symbol_index.json").get("symbols", []):
            if isinstance(sym, dict) and sym.get("path") in changed_paths:
                changed_symbol_names.add(str(sym.get("name", "")))
                changed_symbol_names.add(str(sym.get("id", "")))
    except (OSError, json.JSONDecodeError):
        pass

    for edge in graph.get("edges", []):
        if not isinstance(edge, dict):
            continue
        to_sym = str(edge.get("to_symbol", ""))
        # Match Type.Method or bare method
        bare = to_sym.split(".")[-1] if to_sym else ""
        if to_sym in changed_symbol_names or bare in changed_symbol_names:
            fp = edge.get("from_path")
            if isinstance(fp, str) and fp:
                affected.add(fp)

    # SQL: if a procedure definition path changed, mark referencing code paths
    changed_proc_names: set[str] = set()
    for proc in sql.get("procedures", []):
        if isinstance(proc, dict) and proc.get("path") in changed_paths:
            changed_proc_names.add(str(proc.get("name", "")).lower())
    for ref in sql.get("references", []):
        if not isinstance(ref, dict):
            continue
        if str(ref.get("procedure", "")).lower() in changed_proc_names:
            rp = ref.get("path")
            if isinstance(rp, str) and rp:
                affected.add(rp)
        # If a C# file that calls SQL changed, keep it
        if ref.get("path") in changed_paths:
            affected.add(str(ref.get("path")))

    return affected


def append_run_metrics(repo: Path, metrics: dict[str, Any]) -> None:
    state = state_dir(repo)
    ensure_index_files(state)
    path = state / "run_metrics.json"
    try:
        doc = load_json(path)
    except (OSError, json.JSONDecodeError):
        doc = empty_run_metrics()
    runs = doc.setdefault("runs", [])
    entry = dict(metrics)
    entry.setdefault("recorded_at", utc_now())
    runs.append(entry)
    doc["updated_at"] = utc_now()
    doc["schema_version"] = SCHEMA_VERSION
    write_atomic(path, dump_json(doc))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="DPI incremental intelligence index")
    sub = parser.add_subparsers(dest="command", required=True)

    p_up = sub.add_parser("update", help="Build or incrementally update indexes")
    p_up.add_argument("repo", nargs="?", default=".")
    p_up.add_argument("--full", action="store_true", help="Re-index every file")
    p_up.set_defaults(func=lambda a: update_indexes(Path(a.repo).resolve(), full=a.full))

    p_dep = sub.add_parser("dependents", help="List paths affected by changed files")
    p_dep.add_argument("repo", nargs="?", default=".")
    p_dep.add_argument("--path", action="append", default=[], dest="paths")
    def _deps(a: argparse.Namespace) -> None:
        repo = Path(a.repo).resolve()
        state = state_dir(repo)
        affected = dependents_of_path(state, set(a.paths))
        for p in sorted(affected):
            print(p)
    p_dep.set_defaults(func=_deps)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
