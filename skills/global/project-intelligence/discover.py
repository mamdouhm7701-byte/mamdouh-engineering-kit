#!/usr/bin/env python3
"""Read-only project discovery for the Senior Engineering Kit.

Writes only under <repo>/docs/project-context/. Does not modify application
source, manifests, environment files, or database objects.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

GENERATED_MARKER = "<!-- project-intelligence:generated -->"
MANUAL_MARKER = "<!-- project-intelligence:manual -->"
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
}
EXAMPLE_ENV = {".env.example", ".env.sample", ".env.template"}
SECRET_SUFFIXES = {".pem", ".pfx", ".p12", ".key"}
SECRET_NAMES = {"credentials.json", "secrets.json", "id_rsa", "id_dsa"}
TEXT_EXTENSIONS = {
    ".cs",
    ".csproj",
    ".sln",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".vue",
    ".json",
    ".dart",
    ".yaml",
    ".yml",
    ".sql",
    ".prisma",
    ".xml",
    ".md",
    ".html",
    ".css",
    ".scss",
    ".py",
    ".go",
    ".php",
    ".rb",
    ".gradle",
    ".kts",
}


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


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def is_secret(path: Path) -> bool:
    name = path.name.lower()
    if name in SECRET_NAMES or path.suffix.lower() in SECRET_SUFFIXES:
        return True
    if name == ".env":
        return True
    if name.startswith(".env.") and name not in EXAMPLE_ENV:
        return True
    return False


def inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def iter_files(repo: Path, output: Path) -> list[Path]:
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(repo, followlinks=False):
        current = Path(dirpath)
        if current == output or (output.exists() and inside(current, output)):
            dirnames[:] = []
            continue
        dirnames[:] = [
            name
            for name in dirnames
            if name not in IGNORE_DIRS and (not name.startswith(".") or name == ".github")
        ]
        for filename in filenames:
            path = current / filename
            if path.is_symlink() and not inside(path.resolve(), repo):
                continue
            found.append(path)
    return found


def read_safe(path: Path) -> str | None:
    if is_secret(path) or not path.is_file():
        return None
    if path.stat().st_size > 512_000:
        return None
    allowed_names = EXAMPLE_ENV | {
        "dockerfile",
        "makefile",
        "pubspec.yaml",
        "package.json",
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
    if path.suffix.lower() not in TEXT_EXTENSIONS and path.name.lower() not in allowed_names:
        return None
    try:
        return path.read_text(errors="replace")
    except OSError:
        return None


def fingerprint(repo: Path, files: list[Path]) -> str:
    digest = hashlib.sha256()
    for path in sorted(files, key=lambda item: item.as_posix()):
        relative = path.relative_to(repo).as_posix()
        digest.update(relative.encode())
        digest.update(str(path.stat().st_size).encode())
        if not is_secret(path) and path.stat().st_size <= 200_000:
            content = read_safe(path)
            if content is not None:
                digest.update(content.encode("utf-8", errors="replace"))
    return digest.hexdigest()


def load_json(text: str) -> dict | None:
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def env_keys(text: str) -> list[str]:
    keys: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key = stripped.split("=", 1)[0].strip()
        if key:
            keys.append(key)
    return keys


def scan(repo: Path, files: list[Path]) -> dict:
    facts: dict = {
        "readme": None,
        "packages": [],
        "frameworks": [],
        "entry_points": [],
        "routes": [],
        "sql": [],
        "prisma_models": [],
        "dbsets": [],
        "tests": [],
        "test_tools": [],
        "deploy": [],
        "secrets": [],
        "example_keys": [],
        "auth_files": [],
        "integration_files": [],
        "extensions": Counter(),
        "top_dirs": sorted({path.relative_to(repo).parts[0] for path in files if path.relative_to(repo).parts}),
        "modules": [],
        "unreadable": [],
    }
    for path in files:
        relative = path.relative_to(repo).as_posix()
        if is_secret(path):
            facts["secrets"].append(relative)
            continue
        if path.suffix:
            facts["extensions"][path.suffix.lower()] += 1
        name = path.name.lower()
        if name in {"readme.md", "readme.txt"} and facts["readme"] is None:
            text = read_safe(path)
            if text:
                paragraph = next((line.strip() for line in text.splitlines() if line.strip() and not line.startswith("#")), "")
                facts["readme"] = {"path": relative, "paragraph": paragraph[:500]}
        if "integration" in path.stem.lower():
            facts["integration_files"].append(relative)
        if any(token in path.stem.lower() for token in ("auth", "login", "permission")):
            facts["auth_files"].append(relative)
        if name in {"dockerfile", "azure-pipelines.yml", "fly.toml", "app.yaml"} or relative.startswith(".github/workflows/"):
            facts["deploy"].append(relative)
        if re.search(r"(test|spec|Tests)\.", path.name) or "/test/" in f"/{relative.lower()}/" or relative.lower().startswith("test/"):
            facts["tests"].append(relative)
        text = read_safe(path)
        if text is None and path.stat().st_size > 512_000:
            facts["unreadable"].append(relative)
            continue
        if text is None:
            continue
        if path.name == "package.json":
            data = load_json(text)
            if data is None:
                facts["packages"].append({"path": relative, "error": "invalid json"})
                continue
            deps = {}
            for section in ("dependencies", "devDependencies"):
                values = data.get(section) or {}
                if isinstance(values, dict):
                    deps.update({str(key): str(value) for key, value in values.items()})
            scripts = data.get("scripts") if isinstance(data.get("scripts"), dict) else {}
            facts["packages"].append(
                {"path": relative, "name": data.get("name"), "dependencies": deps, "scripts": scripts}
            )
            facts["modules"].append(relative)
            detect_node_frameworks(facts, relative, deps)
            for tool in ("jest", "vitest", "mocha", "playwright"):
                if tool in deps:
                    facts["test_tools"].append(f"{tool} ({relative})")
            if "test" in scripts:
                facts["test_tools"].append(f"npm script test ({relative})")
        elif path.name == "pubspec.yaml":
            facts["modules"].append(relative)
            match = re.search(r"^name:\s*(\S+)", text, re.M)
            if "sdk: flutter" in text or re.search(r"^  flutter:\s*$", text, re.M):
                facts["frameworks"].append({"name": "Flutter", "evidence": relative, "version": match.group(1) if match else ""})
        elif path.suffix == ".csproj":
            facts["modules"].append(relative)
            framework = "ASP.NET Core" if "Microsoft.NET.Sdk.Web" in text else ".NET"
            target = re.search(r"<TargetFramework>([^<]+)</TargetFramework>", text)
            facts["frameworks"].append(
                {"name": framework, "evidence": relative, "version": target.group(1) if target else ""}
            )
            for package in re.findall(r'<PackageReference\s+Include="([^"]+)"', text):
                if package.lower() in {"xunit", "nunit", "mstest.testframework"}:
                    facts["test_tools"].append(f"{package} ({relative})")
        elif path.suffix == ".sln":
            facts["modules"].append(relative)
        elif path.name == "go.mod":
            facts["modules"].append(relative)
            match = re.search(r"^module\s+(\S+)", text, re.M)
            add_framework(facts, "Go", relative, match.group(1) if match else "")
        elif path.name == "composer.json":
            facts["modules"].append(relative)
            data = load_json(text) or {}
            require = data.get("require") if isinstance(data.get("require"), dict) else {}
            if "laravel/framework" in require:
                add_framework(facts, "Laravel", relative, str(require.get("laravel/framework", "")))
            else:
                add_framework(facts, "PHP", relative, "")
        elif path.name in {"pom.xml", "build.gradle", "build.gradle.kts"}:
            facts["modules"].append(relative)
            add_framework(facts, "Spring" if "spring" in text.lower() else "Java", relative, "")
        elif path.name in {"pyproject.toml", "requirements.txt"}:
            facts["modules"].append(relative)
            lower = text.lower()
            if "django" in lower:
                add_framework(facts, "Django", relative, "")
            elif "fastapi" in lower:
                add_framework(facts, "FastAPI", relative, "")
            else:
                add_framework(facts, "Python", relative, "")
        elif path.name == "Gemfile":
            facts["modules"].append(relative)
            add_framework(facts, "Rails" if re.search(r"gem ['\"]rails['\"]", text) else "Ruby", relative, "")
        elif path.name == "Cargo.toml":
            facts["modules"].append(relative)
            add_framework(facts, "Rust", relative, "")
        elif is_entry_point(relative, path.name):
            facts["entry_points"].append(relative)
        elif path.name in EXAMPLE_ENV or path.name.lower() in EXAMPLE_ENV:
            facts["example_keys"].extend(f"{key} ({relative})" for key in env_keys(text))
        if path.suffix == ".sql":
            facts["sql"].append(relative)
            facts["sql"].extend(
                f"procedure {name} ({relative})"
                for name in re.findall(
                    r"CREATE\s+(?:OR\s+ALTER\s+)?PROC(?:EDURE)?\s+([\[\]\w\.]+)",
                    text,
                    re.I,
                )
            )
        if path.suffix == ".prisma":
            facts["prisma_models"].extend(
                f"{name} ({relative})" for name in re.findall(r"^model\s+(\w+)\s+\{", text, re.M)
            )
        if path.suffix == ".cs":
            facts["dbsets"].extend(f"{name} ({relative})" for name in re.findall(r"DbSet<(\w+)>", text))
        if path.suffix == ".go" and "github.com/gin-gonic/gin" in text:
            add_framework(facts, "Gin", relative, "")
        collect_routes(facts, relative, text)
    return facts


def add_framework(facts: dict, name: str, evidence: str, version: str) -> None:
    facts["frameworks"].append({"name": name, "evidence": evidence, "version": version})


def detect_node_frameworks(facts: dict, relative: str, deps: dict) -> None:
    checks = (
        ("vue", "Vue"),
        ("react", "React"),
        ("next", "Next.js"),
        ("@nestjs/core", "NestJS"),
        ("express", "Express"),
        ("@angular/core", "Angular"),
        ("svelte", "Svelte"),
    )
    for package, label in checks:
        if package in deps:
            facts["frameworks"].append({"name": label, "evidence": relative, "version": deps[package]})


def collect_routes(facts: dict, relative: str, text: str) -> None:
    patterns = (
        re.compile(r"\[(?:Http(Get|Post|Put|Delete|Patch)|Route)\s*(?:\(\s*\"([^\"]*)\"\s*\))?\s*\]"),
        re.compile(r"@(Get|Post|Put|Delete|Patch|Controller)\(\s*['\"]([^'\"]+)['\"]"),
        re.compile(r"\b(?:app|router)\.(get|post|put|delete|patch)\(\s*['\"]([^'\"]+)['\"]"),
        re.compile(r"\.(GET|POST|PUT|DELETE|PATCH)\(\s*\"([^\"]+)\""),
        re.compile(r"Route::(get|post|put|delete|patch)\(\s*['\"]([^'\"]+)['\"]"),
        re.compile(r"@(Get|Post|Put|Delete|Patch)Mapping\(\s*\"([^\"]+)\""),
        re.compile(r"\bpath\(\s*['\"]([^'\"]+)['\"]"),
    )
    for pattern in patterns:
        for match in pattern.finditer(text):
            if match.lastindex == 1:
                verb, route = "path", match.group(1) or ""
            else:
                verb, route = match.group(1), match.group(2) or ""
            facts["routes"].append(f"{verb} {route}".strip() + f" ({relative})")
    collect_frontend_routes(facts, relative, text)


def collect_frontend_routes(facts: dict, relative: str, text: str) -> None:
    name = Path(relative).name.lower()
    router_file = "router" in name or name.startswith("routes.")
    router_text = any(
        token in text
        for token in ("vue-router", "VueRouter", "createRouter", "createBrowserRouter", "react-router", "GoRouter")
    )
    if not router_file and not router_text:
        return
    for match in re.finditer(r"""\bpath\s*:\s*['"]([^'"]+)['"]""", text):
        facts["routes"].append(f"screen {match.group(1)} ({relative})")
    for match in re.finditer(r"""<Route[^>]*\spath=["']([^"']+)["']""", text):
        facts["routes"].append(f"screen {match.group(1)} ({relative})")


FRONTEND_NAMES = {"Vue", "React", "Next.js", "Angular", "Flutter", "Svelte"}
BACKEND_NAMES = {"NestJS", "Express", "ASP.NET Core", "Django", "Laravel", "Spring", "Rails", "FastAPI", "Gin"}


def is_entry_point(relative: str, name: str) -> bool:
    if name in {"Program.cs", "Startup.cs", "main.dart"}:
        return True
    suffixes = (
        "src/main.js",
        "src/main.ts",
        "src/index.js",
        "src/index.ts",
        "lib/main.dart",
        "server/index.js",
    )
    return relative in suffixes or relative.endswith(tuple("/" + item for item in suffixes))


def project_kind(name: str) -> str:
    if name in FRONTEND_NAMES:
        return "frontend"
    if name in BACKEND_NAMES:
        return "backend"
    if name == ".NET":
        return "library"
    return ""


def project_groups(facts: dict) -> list[dict]:
    grouped: dict[str, list[dict]] = {}
    order: list[str] = []
    for item in facts["frameworks"]:
        evidence = str(item["evidence"])
        if evidence not in grouped:
            order.append(evidence)
            grouped[evidence] = []
        grouped[evidence].append(item)
    groups: list[dict] = []
    for evidence in order:
        folder = evidence.rsplit("/", 1)[0] if "/" in evidence else "."
        kinds: list[str] = []
        labels: list[str] = []
        for item in grouped[evidence]:
            kind = project_kind(str(item["name"]))
            if kind and kind not in kinds:
                kinds.append(kind)
            label = f"{item['name']} {item['version']}".strip()
            if label not in labels:
                labels.append(label)
        groups.append(
            {
                "folder": folder,
                "evidence": evidence,
                "kind_text": " and ".join(kinds) if kinds else "UNKNOWN",
                "labels": labels,
            }
        )
    return groups


def project_lines(facts: dict) -> list[str]:
    lines = [
        bullet(
            "VERIFIED",
            f"`{group['folder']}/` is {group['kind_text']}. {', '.join(group['labels'])} from `{group['evidence']}`.",
        )
        for group in project_groups(facts)
    ]
    if lines:
        return lines
    return [
        bullet(
            "UNKNOWN",
            "No supported framework manifest was found. Folder names were not used as a project type.",
        )
    ]


def located_path(item: str) -> str:
    if item.endswith(")") and " (" in item:
        return item.rsplit(" (", 1)[1][:-1]
    return item


def owning_folder(relative: str, folders: list[str]) -> str | None:
    match: str | None = None
    for folder in folders:
        if folder == ".":
            if match is None:
                match = folder
            continue
        if relative == folder or relative.startswith(folder + "/"):
            if match is None or match == "." or len(folder) > len(match):
                match = folder
    return match


def project_doc_name(folder: str) -> str:
    if folder == ".":
        return "projects/root.md"
    return f"projects/{folder}.md"


def add_project_files(docs: dict[str, str], facts: dict) -> None:
    groups = project_groups(facts)
    folders = [group["folder"] for group in groups]
    by_folder: dict[str, list[dict]] = {}
    for group in groups:
        by_folder.setdefault(group["folder"], []).append(group)
    for folder, members in by_folder.items():
        identity = [
            bullet(
                "VERIFIED",
                f"`{folder}/` is {member['kind_text']}. {', '.join(member['labels'])} from `{member['evidence']}`.",
            )
            for member in members
        ]

        def owned(items: list[str]) -> list[str]:
            return [item for item in items if owning_folder(located_path(item), folders) == folder]

        inside = [
            bullet("VERIFIED", item if " (" in item else f"`{item}`")
            for item in owned(facts["entry_points"]) + owned(facts["routes"]) + owned(facts["sql"]) + owned(facts["dbsets"]) + owned(facts["prisma_models"])
        ]
        if not inside:
            inside = [
                bullet("UNKNOWN", "No entry point, route, SQL procedure, or data type in this folder was matched.")
            ]
        title = "root" if folder == "." else folder
        docs[project_doc_name(folder)] = "\n".join(
            [
                f"# {title}",
                "",
                section("Identity", identity),
                section("Inside this folder", inside),
                section(
                    "Behavior",
                    [
                        bullet(
                            "UNKNOWN",
                            "Behavior was not read. Open the entry points and routes and the code they call, including a file outside this folder. The project may use any language. Replace this line with what those files do. Cite each file. Name any called file you did not open as UNKNOWN. Do not invent a business rule.",
                        )
                    ],
                ),
            ]
        )


def bullet(label: str, text: str) -> str:
    return f"- [{label}] {text}"


def section(title: str, lines: list[str]) -> str:
    body = "\n".join(lines) if lines else bullet("UNKNOWN", "Not found in the files that were read.")
    return f"## {title}\n\n{body}\n"


def build_documents(repo: Path, facts: dict, version: str) -> dict[str, str]:
    docs: dict[str, str] = {}
    purpose = (
        bullet("VERIFIED", f"README `{facts['readme']['path']}` says: {facts['readme']['paragraph']}")
        if facts["readme"] and facts["readme"]["paragraph"]
        else bullet("UNKNOWN", "No README paragraph was found. The product purpose was not invented.")
    )
    docs["project-overview.md"] = "\n".join(
        [
            f"# {repo.name}",
            "",
            section(
                "Identity",
                [
                    bullet("VERIFIED", f"Repository directory name is `{repo.name}`."),
                    purpose,
                ],
            ),
        ]
    )
    framework_lines = [
        bullet("VERIFIED", f"{item['name']} {item['version']}".strip() + f" from `{item['evidence']}`.")
        for item in facts["frameworks"]
    ] or [bullet("UNKNOWN", "No supported framework manifest was found.")]
    package_lines = [
        bullet("VERIFIED", f"Manifest `{item['path']}`.")
        for item in facts["packages"]
    ]
    docs["technology-stack.md"] = "\n".join(
        [
            "# Technology stack",
            "",
            section("Frameworks", framework_lines),
            section("Manifests", package_lines or [bullet("UNKNOWN", "No package.json was found.")]),
            section(
                "Commands",
                [
                    bullet("VERIFIED", f"`{name}` in `{item['path']}`: `{command}`")
                    for item in facts["packages"]
                    for name, command in (item.get("scripts") or {}).items()
                ]
                or [bullet("UNKNOWN", "No package script commands were found.")],
            ),
        ]
    )
    docs["architecture.md"] = "\n".join(
        [
            "# Architecture",
            "",
            section(
                "Top-level contents",
                [bullet("VERIFIED", f"`{name}` exists at the repository root.") for name in facts["top_dirs"]]
                or [bullet("UNKNOWN", "No files were discovered.")],
            ),
            section(
                "What was not inferred",
                [
                    bullet(
                        "UNKNOWN",
                        "Folder names were not treated as proof of Clean Architecture, CQRS, or any other pattern.",
                    )
                ],
            ),
        ]
    )
    docs["projects.md"] = "\n".join(
        [
            "# Projects",
            "",
            "Read this file and each project's Behavior section before opening application code. Choose the folders the request touches by matching the request to those Behavior sections. State the folders and cite the Behavior file. Open those folders only.",
            "",
            section("Projects", project_lines(facts)),
        ]
    )
    docs["module-map.md"] = "\n".join(
        [
            "# Module map",
            "",
            section(
                "Projects and packages",
                [bullet("VERIFIED", f"`{path}`") for path in facts["modules"]]
                or [bullet("UNKNOWN", "No project or package manifest was found.")],
            ),
        ]
    )
    docs["business-domains.md"] = "\n".join(
        [
            "# Business domains",
            "",
            section(
                "Domains",
                [
                    bullet(
                        "UNKNOWN",
                        "Business domains are not inferred from file names or frameworks. Fill this section from the implementation and mark each rule VERIFIED.",
                    )
                ],
            ),
        ]
    )
    docs["business-workflows.md"] = "\n".join(
        [
            "# Business workflows",
            "",
            section(
                "Workflows",
                [
                    bullet(
                        "UNKNOWN",
                        "End-to-end workflows were not invented. Trace each one from its entry point before writing it here.",
                    )
                ],
            ),
        ]
    )
    if any(item["name"] in {"ASP.NET Core", ".NET", "NestJS", "Express"} for item in facts["frameworks"]) or facts["entry_points"]:
        docs["backend-architecture.md"] = "\n".join(
            [
                "# Backend",
                "",
                section("Entry points", [bullet("VERIFIED", f"`{path}`") for path in facts["entry_points"]] or [bullet("UNKNOWN", "No known backend entry point was found.")]),
                section("Framework evidence", framework_lines),
            ]
        )
    frontend = [item for item in facts["frameworks"] if item["name"] in {"Vue", "React", "Next.js", "Angular", "Flutter"}]
    if frontend:
        docs["frontend-architecture.md"] = "\n".join(
            [
                "# Frontend",
                "",
                section("Detected clients", [bullet("VERIFIED", f"{item['name']} {item['version']}".strip() + f" from `{item['evidence']}`.") for item in frontend]),
                section("Entry points", [bullet("VERIFIED", f"`{path}`") for path in facts["entry_points"]] or [bullet("UNKNOWN", "No known UI entry point was found.")]),
            ]
        )
    if facts["sql"] or facts["prisma_models"] or facts["dbsets"]:
        docs["database-architecture.md"] = "\n".join(
            [
                "# Database",
                "",
                section("SQL files and procedures", [bullet("VERIFIED", item) for item in facts["sql"]] or [bullet("UNKNOWN", "No SQL file was found.")]),
                section("Prisma models", [bullet("VERIFIED", item) for item in facts["prisma_models"]] or [bullet("UNKNOWN", "No Prisma schema model was found.")]),
                section("EF DbSet properties", [bullet("VERIFIED", item) for item in facts["dbsets"]] or [bullet("UNKNOWN", "No DbSet property was found.")]),
                section("Not done", [bullet("UNKNOWN", "The script does not connect to a database and does not read indexes or live constraints.")]),
            ]
        )
    if facts["routes"]:
        docs["api-reference.md"] = "\n".join(
            [
                "# API reference",
                "",
                section("Discovered routes", [bullet("VERIFIED", route) for route in facts["routes"]]),
                section("Limit", [bullet("INFERRED", "Route strings were extracted with patterns. Handlers without those attributes are not listed.")]),
            ]
        )
    if facts["extensions"]:
        common = ", ".join(f"`{ext}` ({count})" for ext, count in facts["extensions"].most_common(8))
        docs["coding-conventions.md"] = "\n".join(
            [
                "# Coding conventions",
                "",
                section("File types", [bullet("VERIFIED", f"Counted source-like files: {common}.")]),
                section("Style", [bullet("UNKNOWN", "Naming, layering, and review rules were not copied from a generic style guide.")]),
            ]
        )
    if facts["tests"] or facts["test_tools"]:
        docs["testing-strategy.md"] = "\n".join(
            [
                "# Testing",
                "",
                section("Tools", [bullet("VERIFIED", item) for item in sorted(set(facts["test_tools"]))] or [bullet("UNKNOWN", "No test framework package was found.")]),
                section("Files", [bullet("VERIFIED", path) for path in facts["tests"][:50]] or [bullet("UNKNOWN", "No test file name was matched.")]),
            ]
        )
    if facts["deploy"]:
        docs["deployment-and-infrastructure.md"] = "\n".join(
            [
                "# Deployment",
                "",
                section("Files", [bullet("VERIFIED", path) for path in facts["deploy"]]),
            ]
        )
    if facts["secrets"] or facts["example_keys"] or facts["auth_files"]:
        docs["security-and-permissions.md"] = "\n".join(
            [
                "# Security",
                "",
                section("Secret files not read", [bullet("VERIFIED", f"`{path}` exists and its contents were not copied.") for path in facts["secrets"]] or [bullet("UNKNOWN", "No secret filename was detected.")]),
                section("Example environment keys", [bullet("VERIFIED", key) for key in facts["example_keys"]] or [bullet("UNKNOWN", "No example environment file was found.")]),
                section("Auth-related filenames", [bullet("VERIFIED", f"`{path}`") for path in facts["auth_files"]] or [bullet("UNKNOWN", "No auth-related filename was found. This is not proof that authentication is absent.")]),
            ]
        )
    if facts["integration_files"]:
        docs["integrations.md"] = "\n".join(
            [
                "# Integrations",
                "",
                section("Files", [bullet("VERIFIED", f"`{path}` has integration in its name. Behavior was not inferred.") for path in facts["integration_files"]]),
            ]
        )
    docs["project-overview.md"] += f"\nToolkit version recorded by the scanner: `{version}`.\n"
    add_project_files(docs, facts)
    return docs


def render(body: str) -> str:
    return f"{GENERATED_MARKER}\n\n{body.rstrip()}\n"


def decide(path: Path, content: str, old_hashes: dict, refresh: bool, document_name: str | None = None) -> str:
    if not path.exists():
        return "write"
    current = path.read_text(errors="replace")
    if MANUAL_MARKER in current:
        return "preserve"
    if sha256_text(current) == sha256_text(content):
        return "unchanged"
    previous = old_hashes.get(document_name or path.name)
    if not refresh and previous and sha256_text(current) != previous:
        return "preserve"
    if previous is None and GENERATED_MARKER not in current:
        return "preserve"
    return "write"


def load_state(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError:
        return {}
    return data if isinstance(data, dict) else {}


def write_state(path: Path, version: str, fingerprint_value: str, files: list[str], documents: dict, previous: list[str]) -> None:
    added = sorted(set(files) - set(previous))
    removed = sorted(set(previous) - set(files))
    payload = {
        "toolkitVersion": version,
        "discoveredAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "fingerprint": fingerprint_value,
        "files": files,
        "added": added,
        "removed": removed,
        "documents": documents,
    }
    path.write_text(json.dumps(payload, indent=2) + "\n")
    return added, removed


def discover(repo: Path, output: Path, refresh: bool) -> None:
    repo = repo.resolve()
    if not repo.is_dir():
        fail(f"Repository does not exist: {repo}")
    output = output.resolve()
    if not inside(output, repo) or output == repo:
        fail(f"Refusing to write outside the repository: {output}")
    version = kit_version(Path(__file__))
    files = iter_files(repo, output)
    source_list = [path.relative_to(repo).as_posix() for path in files]
    digest = fingerprint(repo, files)
    facts = scan(repo, files)
    planned = build_documents(repo, facts, version)
    output.mkdir(parents=True, exist_ok=True)
    state_path = output / ".discovery.json"
    state = load_state(state_path)
    old_hashes = state.get("documents") if isinstance(state.get("documents"), dict) else {}
    decisions = {name: decide(output / name, render(body), old_hashes, refresh, name) for name, body in planned.items()}
    structural_change = state.get("fingerprint") != digest or any(value == "write" for value in decisions.values())
    if state and state.get("fingerprint") == digest and not refresh and not structural_change:
        preserved = [name for name, decision in decisions.items() if decision == "preserve"]
        write_state(state_path, version, digest, source_list, old_hashes, state.get("files") or [])
        print("No structural change. Documentation left as-is.")
        print("Preserved edits: " + (", ".join(preserved) if preserved else "none"))
        return
    written: list[str] = []
    preserved: list[str] = []
    new_hashes = dict(old_hashes)
    report_names = set(planned)
    for name, body in planned.items():
        path = output / name
        content = render(body)
        decision = decisions[name]
        if decision == "write":
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
            new_hashes[name] = sha256_text(content)
            written.append(name)
        elif decision == "preserve":
            preserved.append(name)
        elif decision == "unchanged" and path.name in new_hashes:
            pass
        elif path.is_file():
            new_hashes[name] = sha256_text(path.read_text(errors="replace"))
    added, removed = [], []
    previous_files = state.get("files") if isinstance(state.get("files"), list) else []
    added = sorted(set(source_list) - set(previous_files))
    removed = sorted(set(previous_files) - set(source_list))
    present = sorted(name for name in report_names if (output / name).is_file())
    skipped = [
        "technical-debt.md: no debt was invented",
        "integrations.md: no integration filename" if "integrations.md" not in planned else "",
        "api-reference.md: no route pattern matched" if "api-reference.md" not in planned else "",
        "database-architecture.md: no SQL, Prisma model, or DbSet" if "database-architecture.md" not in planned else "",
    ]
    report = "\n".join(
        [
            "# Discovery report",
            "",
            bullet("VERIFIED", f"Toolkit version `{version}`."),
            bullet("VERIFIED", f"Fingerprint `{digest}`."),
            section("Wrote", [bullet("VERIFIED", name) for name in written] or [bullet("VERIFIED", "No generated file needed a rewrite.")]),
            section("Preserved", [bullet("VERIFIED", name) for name in preserved] or [bullet("VERIFIED", "No edited document needed preserving.")]),
            section("Present", [bullet("VERIFIED", name) for name in present]),
            section("Skipped", [bullet("UNKNOWN", line) for line in skipped if line]),
            section("Source paths added", [bullet("VERIFIED", path) for path in added] or [bullet("VERIFIED", "None since the previous discovery.")]),
            section("Source paths removed", [bullet("VERIFIED", path) for path in removed] or [bullet("VERIFIED", "None since the previous discovery.")]),
            section("Secret files left unread", [bullet("VERIFIED", path) for path in facts["secrets"]] or [bullet("VERIFIED", "None detected.")]),
            section("Limits", [bullet("UNKNOWN", "Business rules, live database objects, and unread large files are not described as facts.")]),
        ]
    )
    index_lines = [bullet("VERIFIED", f"`{name}`") for name in present]
    index_lines.append(bullet("VERIFIED", "`.discovery.json` stores the toolkit version, timestamp, and document hashes."))
    index = "\n".join(["# Project context", "", "These files are project evidence generated by Project Intelligence.", "", section("Documents", index_lines)])
    for name, body in (("README.md", index), ("discovery-report.md", report)):
        path = output / name
        content = render(body)
        decision = decide(path, content, old_hashes, refresh)
        if decision == "preserve":
            preserved.append(name)
        else:
            path.write_text(content)
            new_hashes[name] = sha256_text(content)
            written.append(name)
    write_state(state_path, version, digest, source_list, new_hashes, previous_files)
    print(f"Project context written to {output}")
    print("Wrote: " + ", ".join(written))
    print("Preserved: " + (", ".join(preserved) if preserved else "none"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate read-only project context documentation")
    parser.add_argument("repo", type=Path, nargs="?", default=Path("."))
    parser.add_argument("--output", default="docs/project-context")
    parser.add_argument("--refresh", action="store_true", help="Regenerate kit documents except manually marked files.")
    args = parser.parse_args()
    repo = args.repo.resolve()
    output = Path(args.output)
    if not output.is_absolute():
        output = repo / output
    try:
        discover(repo, output, args.refresh)
    except BrokenPipeError:
        sys.exit(1)


if __name__ == "__main__":
    main()
