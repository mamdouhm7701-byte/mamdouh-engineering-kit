#!/usr/bin/env python3
"""Deterministic read-only inventory and checkpoint builder for Deep Project Intelligence.

Writes only under <repo>/docs/deep-analysis/ (or the configured in-repo output).
Never modifies application source, documentation sources, manifests, environment
files, or database objects. Does not copy secret values.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

GENERATED_MARKER = "<!-- deep-analysis:generated -->"
MANUAL_MARKER = "<!-- deep-analysis:manual -->"

VALID_STATUSES = (
    "Not Started",
    "Discovered",
    "Opened",
    "Partially Analyzed",
    "Fully Analyzed",
    "Requires Further Investigation",
    "Excluded With Reason",
)

PRESERVED_STATUSES = {
    "Opened",
    "Partially Analyzed",
    "Fully Analyzed",
}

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
}

EXAMPLE_ENV = {".env.example", ".env.sample", ".env.template"}
SECRET_SUFFIXES = {".pem", ".pfx", ".p12", ".key", ".keystore", ".jks"}
SECRET_NAMES = {
    "credentials",
    "credentials.json",
    "secrets.json",
    "appsettings.secrets.json",
    "id_rsa",
    "id_dsa",
    "id_ed25519",
    "id_ecdsa",
    ".npmrc",
    ".pypirc",
    ".netrc",
}
ALLOWED_HIDDEN_DIRS = {".github", ".cursor", ".circleci", ".devcontainer", ".husky"}

BINARY_SUFFIXES = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".ico",
    ".bmp",
    ".tiff",
    ".pdf",
    ".zip",
    ".tar",
    ".gz",
    ".bz2",
    ".xz",
    ".7z",
    ".rar",
    ".dll",
    ".exe",
    ".so",
    ".dylib",
    ".a",
    ".lib",
    ".pdb",
    ".class",
    ".jar",
    ".war",
    ".nupkg",
    ".snupkg",
    ".pyc",
    ".pyo",
    ".woff",
    ".woff2",
    ".ttf",
    ".otf",
    ".eot",
    ".mp3",
    ".mp4",
    ".wav",
    ".avi",
    ".mov",
    ".sqlite",
    ".db",
    ".wasm",
}

MANIFEST_NAMES = {
    "package.json",
    "pubspec.yaml",
    "go.mod",
    "composer.json",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
    "pyproject.toml",
    "requirements.txt",
    "gemfile",
    "cargo.toml",
}
MANIFEST_SUFFIXES = {".sln", ".csproj", ".vbproj", ".sqlproj"}

DOC_EXTENSIONS = {".md", ".mdx", ".txt", ".rst", ".adoc"}
DB_EXTENSIONS = {".sql", ".prisma"}
CONFIG_EXTENSIONS = {
    ".json",
    ".yaml",
    ".yml",
    ".xml",
    ".config",
    ".toml",
    ".ini",
    ".tf",
    ".tfvars",
    ".bicep",
    ".editorconfig",
    ".resx",
}

LARGE_TEXT_NOTE_BYTES = 512_000
CHUNK_BYTES = 65_536


def fail(message: str) -> None:
    raise SystemExit(message)


def kit_version(script_path: Path) -> str:
    for parent in script_path.resolve().parents:
        if not ((parent / "scripts" / "kit.py").is_file() or (parent / ".kit-id").is_file()):
            continue
        candidate = parent / "VERSION"
        if candidate.is_file() and candidate.read_text().strip():
            return candidate.read_text().strip()
    return "unknown"


def inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def is_secret_name(path: Path) -> bool:
    name = path.name.lower()
    if name in SECRET_NAMES or path.suffix.lower() in SECRET_SUFFIXES:
        return True
    if name == ".env":
        return True
    if name.startswith(".env.") and name not in EXAMPLE_ENV:
        return True
    posix = path.as_posix().lower()
    if posix.endswith((".aws/credentials", ".aws/config", ".docker/config.json", ".kube/config")):
        return True
    return False


def is_secret_any(path: Path) -> bool:
    if is_secret_name(path):
        return True
    try:
        resolved = path.resolve(strict=True)
    except OSError:
        return False
    return is_secret_name(resolved)


def inspect_file(path: Path) -> tuple[int | None, str, str | None, str | None]:
    """Return (line_count, sha256_or_marker, exclusion_reason, note)."""
    if is_secret_any(path):
        return None, "NOT_READ_SECRET", "Secret or credential file; content excluded from reading", None
    try:
        size = path.stat().st_size
    except OSError as exc:
        return None, "UNREADABLE", f"Stat failed: {exc}", None
    if path.suffix.lower() in BINARY_SUFFIXES:
        return None, f"BINARY:{size}", "Binary or non-text asset", None
    try:
        with path.open("rb") as handle:
            head = handle.read(8192)
            is_utf16_bom = head.startswith((b"\xff\xfe", b"\xfe\xff"))
            if not is_utf16_bom and b"\x00" in head:
                return None, f"BINARY:{size}", "Contains null bytes; treated as binary", None
            digest = hashlib.sha256()
            lines = 0
            last_byte = b""
            chunk = head
            while chunk:
                digest.update(chunk)
                if not is_utf16_bom:
                    lines += chunk.count(b"\n")
                last_byte = chunk[-1:]
                chunk = handle.read(CHUNK_BYTES)
        if is_utf16_bom:
            lines = 0
            last_char = ""
            with path.open("r", encoding="utf-16", errors="replace") as txt_handle:
                while True:
                    txt_chunk = txt_handle.read(CHUNK_BYTES)
                    if not txt_chunk:
                        break
                    lines += txt_chunk.count("\n")
                    last_char = txt_chunk[-1]
            if last_char and last_char != "\n":
                lines += 1
        elif last_byte and last_byte != b"\n":
            lines += 1
        note = (
            f"Large text file ({size} bytes); inspect in chunks during analysis."
            if size > LARGE_TEXT_NOTE_BYTES
            else None
        )
        return lines, digest.hexdigest(), None, note
    except OSError as exc:
        return None, "UNREADABLE", f"Read failed: {exc}", None


def is_test_path(relative: str, name: str) -> bool:
    lower_rel = f"/{relative.lower()}/"
    if re.search(r"(?:^|[._-])(test|spec|tests)\.", name, re.I):
        return True
    if Path(name).suffix.lower() in DOC_EXTENSIONS:
        return any(seg in lower_rel for seg in ("/test/", "/tests/", "/__tests__/"))
    if re.search(r"/[^/]*\.(?:test|tests|spec|specs)/", lower_rel):
        return True
    return any(seg in lower_rel for seg in ("/test/", "/tests/", "/__tests__/", "/spec/", "/specs/"))


def is_build_or_deploy(relative: str, name: str) -> bool:
    lower = name.lower()
    if lower in {"dockerfile", "makefile", "jenkinsfile", "azure-pipelines.yml", "fly.toml", "app.yaml"}:
        return True
    if lower.startswith("docker-compose") and lower.endswith((".yml", ".yaml")):
        return True
    if relative.startswith(".github/workflows/") or relative.startswith(".circleci/"):
        return True
    return Path(name).suffix.lower() in {".sh", ".ps1", ".bat", ".cmd"}


def classify_file(relative: str, path: Path) -> str:
    name = path.name
    lower_name = name.lower()
    suffix = path.suffix.lower()
    lower_rel = f"/{relative.lower()}/"

    if lower_name in {".cursorrules", "agents.md", "claude.md"} or suffix == ".mdc" or relative.startswith(".cursor/"):
        return "cursor_config"
    if lower_name in MANIFEST_NAMES or suffix in MANIFEST_SUFFIXES:
        return "manifest"
    if is_test_path(relative, name):
        return "test"
    if suffix in DB_EXTENSIONS or any(seg in lower_rel for seg in ("/migrations/", "/stored-procedures/", "/database/")):
        return "database"
    if is_build_or_deploy(relative, name):
        return "build_deploy"
    if suffix in DOC_EXTENSIONS:
        return "documentation"
    if lower_name in EXAMPLE_ENV or lower_name == ".editorconfig" or suffix in CONFIG_EXTENSIONS:
        return "config"
    return "source_code"


def walk_tree(root: Path, skip_roots: list[Path]) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Walk root without following symlink loops, returning regular files and unsafe/dangling symlinks."""
    found: list[Path] = []
    skipped_links: list[tuple[Path, str]] = []
    resolved_skips = [p.resolve() for p in skip_roots]
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        current = Path(dirpath)
        current_resolved = current.resolve()
        if any(current_resolved == s or inside(current_resolved, s) for s in resolved_skips):
            dirnames[:] = []
            continue
        kept_dirs: list[str] = []
        for name in sorted(dirnames):
            if name in IGNORE_DIRS:
                continue
            if name.startswith(".") and name not in ALLOWED_HIDDEN_DIRS:
                continue
            candidate_dir = current / name
            if candidate_dir.is_symlink():
                try:
                    target = candidate_dir.resolve(strict=True)
                    if not inside(target, root):
                        skipped_links.append((candidate_dir, "Symlink directory points outside root"))
                except OSError:
                    skipped_links.append((candidate_dir, "Dangling symlink directory"))
                continue
            kept_dirs.append(name)
        dirnames[:] = kept_dirs
        for filename in sorted(filenames):
            path = current / filename
            if path.is_symlink():
                try:
                    target = path.resolve(strict=True)
                except OSError:
                    skipped_links.append((path, "Dangling symlink"))
                    continue
                if not inside(target, root):
                    skipped_links.append((path, "Symlink target outside scanned root"))
                    continue
                if any(target == s or inside(target, s) for s in resolved_skips):
                    skipped_links.append((path, "Symlink target inside an excluded output folder"))
                    continue
                target_parts = target.relative_to(root.resolve()).parts[:-1]
                if any(part in IGNORE_DIRS or (part.startswith(".") and part not in ALLOWED_HIDDEN_DIRS) for part in target_parts):
                    skipped_links.append((path, "Symlink target inside an ignored or hidden directory"))
                    continue
                if target.is_file():
                    found.append(path)
            elif path.is_file():
                found.append(path)
    return found, skipped_links


def find_manifest_dirs(repo: Path, files: list[Path]) -> list[str]:
    dirs: set[str] = set()
    for path in files:
        if path.name.lower() in MANIFEST_NAMES or path.suffix.lower() in MANIFEST_SUFFIXES:
            rel = path.relative_to(repo).as_posix()
            dirs.add(rel.rsplit("/", 1)[0] if "/" in rel else "root")
    return sorted(dirs)


def owning_project(relative: str, manifest_dirs: list[str]) -> str:
    match: str | None = None
    for folder in manifest_dirs:
        if folder == "root":
            if match is None:
                match = "root"
            continue
        if relative == folder or relative.startswith(folder + "/"):
            if match is None or match == "root" or len(folder) > len(match):
                match = folder
    return match or "root"


def discover_siblings(repo: Path) -> list[Path]:
    parent = repo.parent.resolve()
    if not parent.is_dir() or parent == repo.resolve():
        return []
    siblings: list[Path] = []
    for child in sorted(parent.iterdir(), key=lambda p: p.name.lower()):
        if child.is_symlink() or not child.is_dir() or child.resolve() == repo.resolve():
            continue
        if child.resolve().parent != parent:
            continue
        if child.name.startswith("."):
            continue
        has_git = (child / ".git").exists()
        has_manifest = any(
            (child / name).is_file()
            for name in (
                "package.json",
                "pubspec.yaml",
                "go.mod",
                "composer.json",
                "pom.xml",
                "build.gradle",
                "build.gradle.kts",
                "pyproject.toml",
                "requirements.txt",
                "Gemfile",
                "Cargo.toml",
            )
        ) or any(child.glob("*.sln")) or any(child.glob("*.csproj"))
        if has_git or has_manifest:
            siblings.append(child)
    return siblings


def parse_doc_source_arg(raw: str, repo: Path) -> tuple[str, Path]:
    if "=" in raw:
        label, path_str = raw.split("=", 1)
        label = label.strip()
        path_str = path_str.strip()
    else:
        path_str = raw.strip()
        label = Path(path_str).name or "doc-source"
    if not label:
        fail(f"Invalid --doc-source label in '{raw}'")
    candidate = Path(path_str)
    if not candidate.is_absolute():
        candidate = (repo / candidate).resolve()
    else:
        candidate = candidate.resolve()
    if not candidate.exists():
        fail(f"Documentation source does not exist: {candidate}")
    return label, candidate


def parse_existing_registry(registry_path: Path) -> dict[str, dict]:
    """Parse existing file-analysis-registry.md rows so agent edits survive re-runs."""
    if not registry_path.is_file():
        return {}
    rows: dict[str, dict] = {}
    for line in read_or_fail(registry_path).splitlines():
        if not line.startswith("|"):
            continue
        raw_inner = line.strip().strip("|")
        parts = [cell.replace("\\|", "|").strip() for cell in re.split(r"(?<!\\)\|", raw_inner)]
        if len(parts) < 11:
            continue
        if parts[0] in {"File Path", "---"} or set(parts[0]) <= {"-"}:
            continue
        file_path = parts[0].strip("`")
        status = parts[9]
        if status not in VALID_STATUSES:
            continue
        rows[file_path] = {
            "opened": parts[5],
            "fully_processed": parts[6],
            "symbols": parts[7],
            "dependencies": parts[8],
            "status": status,
            "remaining_work": parts[10],
        }
    return rows


def is_allowed_saved_source(path: Path, repo: Path) -> bool:
    """Accept a checkpoint-saved doc source only if it is a real path under the repo or a sibling of the repo."""
    repo_root = repo.resolve()
    parent = repo_root.parent
    if inside(path, repo_root):
        anchor = repo_root
    elif parent != Path(parent.anchor) and inside(path, parent):
        anchor = parent
    else:
        return False
    try:
        path = path.resolve(strict=True)
    except OSError:
        return False
    if path == anchor:
        return False
    parts = path.relative_to(anchor).parts
    return not any(part.startswith(".") or part in IGNORE_DIRS for part in parts)


def read_or_fail(path: Path) -> str:
    try:
        return path.read_text(errors="replace")
    except OSError as exc:
        fail(f"Cannot read {path}: {exc.strerror or exc}")
        raise AssertionError("unreachable")


def load_checkpoint(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(errors="replace"))
    except (json.JSONDecodeError, OSError):
        return {}
    return data if isinstance(data, dict) else {}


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


def ensure_safe_output(output: Path, repo: Path, refresh: bool) -> None:
    if not inside(output, repo) or output == repo:
        fail(f"Refusing to write outside the repository: {output}")
    if output.exists() and not output.is_dir():
        fail(f"Refusing to use a non-directory as the output folder: {output}")
    git_dir = repo / ".git"
    if git_dir.exists() and (output == git_dir.resolve() or inside(output, git_dir)):
        fail(f"Refusing to write inside .git: {output}")
    for entry_name in ("source-inventory.md", "file-analysis-registry.md", ".checkpoint.json"):
        entry = output / entry_name
        if entry.exists() and not entry.is_file():
            fail(f"Refusing to write over a non-file: {entry}")
    has_kit_md = False
    for md_name in ("source-inventory.md", "file-analysis-registry.md"):
        candidate = output / md_name
        if candidate.is_file():
            text = read_or_fail(candidate)
            if GENERATED_MARKER not in text and MANUAL_MARKER not in text:
                fail(f"Refusing to overwrite existing non-kit file: {candidate}")
            has_kit_md = True
    cp_path = output / ".checkpoint.json"
    if cp_path.is_file():
        try:
            data = json.loads(cp_path.read_text(errors="replace"))
        except (json.JSONDecodeError, OSError):
            data = None
            corrupt = True
        else:
            corrupt = isinstance(data, dict) and "toolkitVersion" in data and not isinstance(data.get("files"), dict)
            if not isinstance(data, dict) or "toolkitVersion" not in data:
                fail(f"Refusing to overwrite existing non-kit file: {cp_path}")
        if corrupt:
            if not has_kit_md:
                fail(f"Refusing to overwrite existing non-kit file: {cp_path}")
            if not refresh:
                fail(
                    f"Checkpoint {cp_path} is corrupted or incomplete. Statuses cannot be trusted, "
                    "so no analysis was carried forward. Rerun with --refresh to rebuild every non-manual row as Discovered."
                )
            print(f"Warning: corrupted checkpoint {cp_path} ignored because --refresh was given.", file=sys.stderr)


def escape_cell(value: object) -> str:
    text = str(value).replace("|", "\\|").replace("\n", " ").strip()
    return text or "-"


def build_inventory(
    repo: Path,
    output: Path,
    doc_sources_raw: list[str],
    include_siblings: bool,
    batch_size: int,
    refresh: bool,
) -> None:
    repo = repo.resolve()
    if not repo.is_dir():
        fail(f"Repository does not exist: {repo}")
    output = output.resolve()
    ensure_safe_output(output, repo, refresh)
    if batch_size < 1:
        fail("--batch-size must be >= 1")

    version = kit_version(Path(__file__))
    checkpoint_path = output / ".checkpoint.json"
    registry_path = output / "file-analysis-registry.md"
    inventory_path = output / "source-inventory.md"

    prior_checkpoint = load_checkpoint(checkpoint_path) if checkpoint_path.is_file() else {}
    raw_prior_files = prior_checkpoint.get("files") if isinstance(prior_checkpoint.get("files"), dict) else {}
    prior_files = {} if refresh else {k: v for k, v in raw_prior_files.items() if isinstance(v, dict)}
    registry_has_manual = registry_path.is_file() and MANUAL_MARKER in read_or_fail(registry_path)
    prior_table = parse_existing_registry(registry_path) if (not refresh or registry_has_manual) else {}

    # Preserve prior explicit doc sources & sibling setting on incremental re-runs when flags are omitted
    doc_sources: list[tuple[str, Path]] = []
    if doc_sources_raw:
        seen_labels: set[str] = set()
        for item in doc_sources_raw:
            label, path_val = parse_doc_source_arg(item, repo)
            if label in seen_labels:
                fail(f"Duplicate --doc-source label: {label}")
            seen_labels.add(label)
            doc_sources.append((label, path_val))
    elif not refresh and isinstance(prior_checkpoint.get("docSources"), list):
        for saved in prior_checkpoint["docSources"]:
            if not isinstance(saved, dict):
                continue
            saved_label = saved.get("label")
            raw_saved_path = saved.get("path")
            if not isinstance(saved_label, str) or not saved_label.strip() or saved_label == "In-Repository Docs":
                continue
            if not isinstance(raw_saved_path, str) or not raw_saved_path.strip():
                continue
            saved_path = Path(raw_saved_path).resolve()
            if is_allowed_saved_source(saved_path, repo):
                doc_sources.append((saved_label, saved_path))

    if not include_siblings and not refresh and prior_checkpoint.get("includeSiblings") is True:
        include_siblings = True

    skip_dirs = [
        output,
        repo / "docs" / "unified",
        repo / "docs" / "project-context",
    ]
    repo_files, repo_skipped_links = walk_tree(repo, skip_dirs)
    manifest_dirs = find_manifest_dirs(repo, repo_files)

    records: dict[str, dict] = {}
    doc_source_summaries: list[dict] = []

    def register_file(
        display_path: str,
        abs_path: Path,
        project_label: str,
        classify_rel: str | None = None,
        is_explicit_doc_source: bool = False,
    ) -> None:
        rel_for_classify = classify_rel or display_path
        category = classify_file(rel_for_classify, abs_path)
        if is_explicit_doc_source and category in {"config", "other"} and abs_path.suffix.lower() in DOC_EXTENSIONS:
            category = "documentation"

        lines, digest, exclusion_reason, large_note = inspect_file(abs_path)
        try:
            size_bytes = abs_path.stat().st_size
        except OSError:
            size_bytes = 0

        is_secret_file = digest == "NOT_READ_SECRET"
        if is_secret_file:
            category = "secret"
        elif exclusion_reason and exclusion_reason.startswith(("Binary", "Contains null")):
            category = "binary"

        prev_cp = prior_files.get(display_path) if isinstance(prior_files.get(display_path), dict) else {}
        prev_row = prior_table.get(display_path) or {}
        prev_status = prev_row.get("status") or prev_cp.get("status")
        # seen_sha256: the content hash the tool last acknowledged for this row. An analyzed status is
        # accepted only while content still matches it, because the registry itself stores no hash.
        seen_hash = prev_cp["seen_sha256"] if "seen_sha256" in prev_cp else prev_cp.get("sha256")
        seen_out = digest

        if exclusion_reason:
            status = "Excluded With Reason"
            remaining = exclusion_reason
            opened = "No"
            fully_processed = "Excluded"
            symbols = "-"
            dependencies = "-"
        else:
            status = "Discovered"
            remaining = large_note or "Open file, extract symbols, trace dependencies, and mark Fully Analyzed."
            opened = "No"
            fully_processed = "No"
            symbols = "-"
            dependencies = "-"

            if prev_status in PRESERVED_STATUSES and (not refresh or registry_has_manual):
                if seen_hash is not None and seen_hash == digest and not exclusion_reason:
                    status = prev_status
                    opened = prev_row.get("opened") or prev_cp.get("opened") or ("Yes" if status != "Discovered" else "No")
                    fully_processed = prev_row.get("fully_processed") or prev_cp.get("fully_processed") or ("Yes" if status == "Fully Analyzed" else "No")
                    symbols = prev_row.get("symbols") or prev_cp.get("symbols") or "-"
                    dependencies = prev_row.get("dependencies") or prev_cp.get("dependencies") or "-"
                    remaining = prev_row.get("remaining_work") or prev_cp.get("remaining_work") or ("none" if status == "Fully Analyzed" else remaining)
                else:
                    status = "Requires Further Investigation"
                    opened = prev_row.get("opened") or prev_cp.get("opened") or "Yes"
                    fully_processed = "No"
                    symbols = prev_row.get("symbols") or prev_cp.get("symbols") or "-"
                    dependencies = prev_row.get("dependencies") or prev_cp.get("dependencies") or "-"
                    remaining = (
                        "Source content changed since the last analysis; re-analyze."
                        if seen_hash is not None
                        else "No stored hash for this analyzed row; re-analyze before accepting it."
                    )
                    if registry_has_manual:
                        # A manual registry is not rewritten, so keep the old hash: the drift stays visible
                        # until the owner resets the row and the content matches again.
                        seen_out = seen_hash
            elif (
                prev_status == "Excluded With Reason"
                and not exclusion_reason
                and seen_hash is not None
                and seen_hash == digest
                and prev_cp.get("sha256") != "REMOVED"
            ):
                # An exclusion the agent recorded stays while the content is unchanged. Removed files are not kept.
                status = "Excluded With Reason"
                remaining = prev_row.get("remaining_work") or prev_cp.get("remaining_work") or remaining
                opened = "No"
                fully_processed = "Excluded"
            elif prev_status == "Requires Further Investigation" and not exclusion_reason:
                status = "Requires Further Investigation"
                opened = prev_row.get("opened") or prev_cp.get("opened") or "Yes"
                fully_processed = "No"
                symbols = prev_row.get("symbols") or prev_cp.get("symbols") or "-"
                dependencies = prev_row.get("dependencies") or prev_cp.get("dependencies") or "-"
                remaining = prev_row.get("remaining_work") or prev_cp.get("remaining_work") or remaining

        records[display_path] = {
            "path": display_path,
            "project": project_label,
            "category": category,
            "lines": lines if lines is not None else "-",
            "size": size_bytes,
            "sha256": digest,
            "opened": opened,
            "fully_processed": fully_processed,
            "symbols": symbols,
            "dependencies": dependencies,
            "status": status,
            "remaining_work": remaining,
            "seen_sha256": seen_out,
        }

    def register_skipped_link(display_path: str, project_label: str, reason: str) -> None:
        records[display_path] = {
            "path": display_path,
            "project": project_label,
            "category": "symlink",
            "lines": "-",
            "size": 0,
            "sha256": "SYMLINK_EXCLUDED",
            "seen_sha256": None,
            "opened": "No",
            "fully_processed": "Excluded",
            "symbols": "-",
            "dependencies": "-",
            "status": "Excluded With Reason",
            "remaining_work": reason,
        }

    for path in repo_files:
        rel = path.relative_to(repo).as_posix()
        project_label = owning_project(rel, manifest_dirs)
        register_file(rel, path, project_label, classify_rel=rel)

    for link_path, reason in repo_skipped_links:
        rel = link_path.relative_to(repo).as_posix()
        register_skipped_link(rel, owning_project(rel, manifest_dirs), reason)

    # Track explicit --doc-source first (only skipping output dir, not docs/project-context or docs/unified)
    for label, source_path in doc_sources:
        origin = "in-repo" if inside(source_path, repo) else "external"
        if source_path.is_file():
            targets = [source_path]
            doc_links: list[tuple[Path, str]] = []
            base = source_path.parent
        else:
            targets, doc_links = walk_tree(source_path, [output])
            base = source_path
        count = 0
        for item in targets:
            count += 1
            if inside(item, repo):
                rel = item.relative_to(repo).as_posix()
                if rel in records:
                    if records[rel]["category"] == "documentation":
                        records[rel]["project"] = f"doc-source:{label}"
                    continue
                register_file(rel, item, f"doc-source:{label}", classify_rel=rel, is_explicit_doc_source=True)
            else:
                rel_ext = item.relative_to(base).as_posix() if item != base else item.name
                display = f"doc-source:{label}/{rel_ext}"
                register_file(display, item, f"doc-source:{label}", classify_rel=rel_ext, is_explicit_doc_source=True)
        for link_item, reason in doc_links:
            rel_ext = link_item.relative_to(base).as_posix()
            display = link_item.relative_to(repo).as_posix() if inside(link_item, repo) else f"doc-source:{label}/{rel_ext}"
            register_skipped_link(display, f"doc-source:{label}", reason)
        doc_source_summaries.append(
            {
                "label": label,
                "path": source_path.as_posix(),
                "origin": origin,
                "count": count,
            }
        )

    other_in_repo_docs = [
        k
        for k, v in records.items()
        if v["category"] == "documentation" and not str(v["project"]).startswith("doc-source:")
    ]
    if other_in_repo_docs:
        doc_source_summaries.append(
            {
                "label": "In-Repository Docs",
                "path": ".",
                "origin": "in-repo",
                "count": len(other_in_repo_docs),
            }
        )

    sibling_names: list[str] = []
    if include_siblings:
        for sibling in discover_siblings(repo):
            sibling_names.append(sibling.name)
            sib_files, sib_links = walk_tree(
                sibling,
                [
                    sibling / "docs" / "deep-analysis",
                    sibling / "docs" / "unified",
                    sibling / "docs" / "project-context",
                ],
            )
            for path in sib_files:
                rel = path.relative_to(sibling).as_posix()
                display = f"../{sibling.name}/{rel}"
                register_file(display, path, f"sibling:{sibling.name}", classify_rel=rel)
            for link_item, reason in sib_links:
                rel = link_item.relative_to(sibling).as_posix()
                display = f"../{sibling.name}/{rel}"
                register_skipped_link(display, f"sibling:{sibling.name}", reason)

    for old_path, old_meta in prior_files.items():
        if old_path not in records:
            records[old_path] = {
                "path": old_path,
                "project": old_meta.get("project", "unknown"),
                "category": old_meta.get("category", "source_code"),
                "lines": old_meta.get("lines", "-"),
                "size": old_meta.get("size", 0),
                "sha256": "REMOVED",
                "seen_sha256": old_meta["seen_sha256"] if "seen_sha256" in old_meta else old_meta.get("sha256"),
                "opened": old_meta.get("opened", "No"),
                "fully_processed": "Excluded",
                "symbols": old_meta.get("symbols", "-"),
                "dependencies": old_meta.get("dependencies", "-"),
                "status": "Excluded With Reason",
                "remaining_work": "File removed from disk since previous inventory checkpoint.",
            }

    ordered_paths = sorted(records.keys())
    category_totals: Counter[str] = Counter()
    category_in_scope: Counter[str] = Counter()
    category_excluded: Counter[str] = Counter()
    status_counts: Counter[str] = Counter()

    pending_paths: list[str] = []
    for path_key in ordered_paths:
        rec = records[path_key]
        cat = rec["category"]
        st = rec["status"]
        category_totals[cat] += 1
        status_counts[st] += 1
        if st == "Excluded With Reason":
            category_excluded[cat] += 1
        else:
            category_in_scope[cat] += 1
        if st in {"Not Started", "Discovered", "Opened", "Partially Analyzed", "Requires Further Investigation"}:
            pending_paths.append(path_key)

    output.mkdir(parents=True, exist_ok=True)
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    doc_lines = [
        "| Label | Path | Origin | File Count |",
        "| --- | --- | --- | --- |",
    ]
    if doc_source_summaries:
        for src in doc_source_summaries:
            doc_lines.append(
                f"| {escape_cell(src['label'])} | `{escape_cell(src['path'])}` | {escape_cell(src['origin'])} | {src['count']} |"
            )
    else:
        doc_lines.append("| None detected | - | - | 0 |")

    cat_lines = [
        "| Category | Total Files | In-Scope | Excluded With Reason |",
        "| --- | --- | --- | --- |",
    ]
    for cat in sorted(category_totals.keys()):
        cat_lines.append(
            f"| `{cat}` | {category_totals[cat]} | {category_in_scope[cat]} | {category_excluded[cat]} |"
        )
    if not category_totals:
        cat_lines.append("| `none` | 0 | 0 | 0 |")

    status_lines = [
        "| Status | File Count |",
        "| --- | --- |",
    ]
    for st in VALID_STATUSES:
        status_lines.append(f"| `{st}` | {status_counts[st]} |")
    status_lines.append(f"| **Total** | **{len(ordered_paths)}** |")

    next_batch = pending_paths[:batch_size]
    batch_lines = (
        [f"- `{p}` (`{records[p]['status']}`, `{records[p]['category']}`)" for p in next_batch]
        if next_batch
        else ["- No pending files remain."]
    )

    inventory_md = "\n".join(
        [
            GENERATED_MARKER,
            "",
            "# Source Inventory",
            "",
            f"- Repository root: `{repo.as_posix()}`",
            f"- Toolkit version: `{version}`",
            f"- Generated at: `{generated_at}`",
            f"- Sibling projects included (one parent level up): `{', '.join(sibling_names) if sibling_names else 'none'}`",
            f"- Batch size: `{batch_size}`",
            f"- Pending files remaining: `{len(pending_paths)}`",
            "",
            "## Documentation Sources",
            "",
            *doc_lines,
            "",
            "## Inventory by Category",
            "",
            *cat_lines,
            "",
            "## Processing Status Summary",
            "",
            *status_lines,
            "",
            "## Ignored Directories (Build / Vendor / VCS / Generated Context)",
            "",
            "- " + ", ".join(f"`{name}`" for name in sorted(IGNORE_DIRS)) + ", hidden dot-directories (except `.github`, `.cursor`, `.circleci`, `.devcontainer`, `.husky`), plus `docs/deep-analysis/`, `docs/unified/`, and `docs/project-context/` (unless a doc directory is passed explicitly with `--doc-source`).",
            "",
            "## Next Batch to Analyze",
            "",
            *batch_lines,
            "",
        ]
    )

    registry_rows = [
        "| File Path | Project / Source | Category | Lines | Size (bytes) | Opened | Fully Processed | Symbols Extracted | Dependencies Discovered | Analysis Status | Remaining Work |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for path_key in ordered_paths:
        rec = records[path_key]
        registry_rows.append(
            "| "
            + " | ".join(
                [
                    f"`{escape_cell(rec['path'])}`",
                    escape_cell(rec["project"]),
                    escape_cell(rec["category"]),
                    escape_cell(rec["lines"]),
                    escape_cell(rec["size"]),
                    escape_cell(rec["opened"]),
                    escape_cell(rec["fully_processed"]),
                    escape_cell(rec["symbols"]),
                    escape_cell(rec["dependencies"]),
                    escape_cell(rec["status"]),
                    escape_cell(rec["remaining_work"]),
                ]
            )
            + " |"
        )

    registry_md = "\n".join(
        [
            GENERATED_MARKER,
            "",
            "# File Analysis Registry",
            "",
            "Allowed statuses: `Not Started`, `Discovered`, `Opened`, `Partially Analyzed`, `Fully Analyzed`, `Requires Further Investigation`, `Excluded With Reason`.",
            "Never mark a file `Fully Analyzed` merely because its name was discovered.",
            "",
            *registry_rows,
            "",
        ]
    )

    def should_write_md(path: Path) -> bool:
        if not path.exists():
            return True
        text = read_or_fail(path)
        return MANUAL_MARKER not in text

    written: list[str] = []
    preserved: list[str] = []
    for path, content in ((inventory_path, inventory_md), (registry_path, registry_md)):
        if should_write_md(path):
            write_atomic(path, content)
            written.append(path.relative_to(repo).as_posix())
        else:
            preserved.append(path.relative_to(repo).as_posix())

    checkpoint_payload = {
        "toolkitVersion": version,
        "generatedAt": generated_at,
        "repoRoot": repo.as_posix(),
        "includeSiblings": include_siblings,
        "siblings": sibling_names,
        "batchSize": batch_size,
        "docSources": doc_source_summaries,
        "counts": {
            "total": len(ordered_paths),
            "pending": len(pending_paths),
            "byCategory": dict(sorted(category_totals.items())),
            "byStatus": {st: status_counts[st] for st in VALID_STATUSES},
        },
        "files": {k: records[k] for k in ordered_paths},
    }
    write_atomic(checkpoint_path, json.dumps(checkpoint_payload, indent=2) + "\n")

    print(f"Deep inventory written to {output}")
    print(f"Total files: {len(ordered_paths)}, Pending: {len(pending_paths)}, Doc sources: {len(doc_source_summaries)}")
    print("Wrote: " + (", ".join(written) if written else "none"))
    if preserved:
        print("Preserved manual files: " + ", ".join(preserved))

    # Incremental intelligence index (best-effort; never fails inventory).
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from intelligence_index import update_indexes

        update_indexes(repo, full=refresh)
    except Exception as exc:  # noqa: BLE001 — inventory must still succeed
        print(f"Warning: intelligence index update skipped: {exc}", file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser(description="Deterministic inventory for Deep Project Intelligence")
    parser.add_argument("repo", type=Path, nargs="?", default=Path("."))
    parser.add_argument("--output", default="docs/deep-analysis")
    parser.add_argument(
        "--doc-source",
        action="append",
        default=[],
        help="Optional documentation source formatted as Label=Path or Path. Repeatable.",
    )
    parser.add_argument(
        "--include-siblings",
        action="store_true",
        help="Also inventory sibling repositories one parent level up.",
    )
    parser.add_argument("--batch-size", type=int, default=25)
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="Reset non-manual registry rows back to Discovered/Excluded With Reason.",
    )
    args = parser.parse_args()
    repo = args.repo.resolve()
    output = Path(args.output)
    if not output.is_absolute():
        output = repo / output
    try:
        build_inventory(repo, output, args.doc_source, args.include_siblings, args.batch_size, args.refresh)
    except BrokenPipeError:
        sys.exit(1)


if __name__ == "__main__":
    main()
