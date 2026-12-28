#!/usr/bin/env python3
"""Validate and install Mohamed's Senior Engineering Kit.

Does not modify Cursor config unless you run install-macos or install-project.
Install never writes ~/.cursor/rules and never deletes files it does not own.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

KIT_ID = "mamdouh-engineering-kit"
ORIGINAL_KIT_ID = "mohamed-senior-engineering-kit"
ROOT = Path(__file__).resolve().parents[1]
MARKER = f"kit:{KIT_ID}"

ALWAYS_RULES = [
    "core-session.mdc",
]

GLOBAL_RULES = [
    "core-session.mdc",
    "existing-codebase-is-the-specification.mdc",
    "never-refactor-without-explicit-requirement.mdc",
    "minimal-localized-changes.mdc",
    "no-new-dependencies-without-approval.mdc",
    "trace-business-logic-before-changing-it.mdc",
    "never-assume-api-or-database-contracts.mdc",
    "preserve-naming-and-conventions.mdc",
    "backward-compatibility.mdc",
    "run-relevant-tests.mdc",
    "never-modify-unrelated-files.mdc",
    "never-claim-unrun-tests.mdc",
    "validate-tenant-branch-authorization.mdc",
    "engineering-workflow.mdc",
    "engineering-practice.mdc",
]

SUPPLEMENTAL_RULES = [
    "git-conventions.mdc",
    "documentation-standards.mdc",
    "observability.mdc",
    "security-baseline.mdc",
]

STACK_RULES = {
    "erp": [
        "dotnet-erp-backend.mdc",
        "sql-server-stored-procedures.mdc",
        "vue-27-erp-frontend.mdc",
        "offline-first-client.mdc",
    ],
    "modern": [
        "flutter-dart.mdc",
        "nestjs-backend.mdc",
        "react-nextjs.mdc",
    ],
}

PROFILES = {
    "core": {
        "skill_dirs": ["global"],
        "extra_skills": [],
        "rules": GLOBAL_RULES + SUPPLEMENTAL_RULES,
    },
    "erp": {
        "skill_dirs": ["global", "dotnet", "vue", "quality"],
        "extra_skills": [],
        "rules": GLOBAL_RULES + STACK_RULES["erp"] + SUPPLEMENTAL_RULES,
    },
    "modern": {
        "skill_dirs": ["global", "modern", "quality"],
        "extra_skills": [
            "dotnet/multi-tenant-security",
            "dotnet/api-contract-validator",
        ],
        "rules": GLOBAL_RULES + STACK_RULES["modern"] + SUPPLEMENTAL_RULES,
    },
    "all": {
        "skill_dirs": ["global", "dotnet", "vue", "modern", "quality"],
        "extra_skills": [],
        "rules": GLOBAL_RULES + STACK_RULES["erp"] + STACK_RULES["modern"] + SUPPLEMENTAL_RULES,
    },
}

EXPECTED_SKILLS = 26
EXPECTED_AGENTS = 9
TEXT_ENCODING = "utf-8"


def read_kit_text(path: Path, *, errors: str | None = None) -> str:
    """Read kit text as UTF-8. Windows locale encodings reject curly quotes in skills."""
    if errors is None:
        return path.read_text(encoding=TEXT_ENCODING)
    return path.read_text(encoding=TEXT_ENCODING, errors=errors)


def write_kit_text(path: Path, text: str) -> None:
    with path.open("w", encoding=TEXT_ENCODING, newline="\n") as stream:
        stream.write(text)


def split_frontmatter(text: str, path: Path) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        fail(f"{path}: missing YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end == -1:
        fail(f"{path}: frontmatter is not closed")
    raw = text[4:end]
    body = text[end + 5 :]
    data: dict[str, str] = {}
    current = None
    for line in raw.splitlines():
        if not line.strip():
            continue
        if line.startswith("  - ") and current:
            data[current] = (data.get(current, "") + "\n" + line[4:]).strip()
            continue
        if ":" not in line:
            fail(f"{path}: cannot parse frontmatter line: {line}")
        key, value = line.split(":", 1)
        current = key.strip()
        data[current] = value.strip().strip('"').strip("'")
    return data, body


def fail(message: str) -> None:
    raise SystemExit(message)


def kit_version() -> str:
    path = ROOT / "VERSION"
    if not path.is_file():
        fail("VERSION file is missing")
    version = read_kit_text(path).strip()
    if not version:
        fail("VERSION file is empty")
    return version


def skill_dirs() -> list[Path]:
    return sorted(p.parent for p in (ROOT / "skills").rglob("SKILL.md"))


def check_name(name: str, path: Path) -> None:
    if not name or len(name) > 64:
        fail(f"{path}: name must be 1-64 characters")
    if name != name.lower() or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in name):
        fail(f"{path}: name must be lowercase letters, numbers, and hyphens")


def validate() -> None:
    plugin = json.loads(read_kit_text(ROOT / ".cursor-plugin" / "plugin.json"))
    if plugin.get("name") != KIT_ID:
        fail("plugin.json name mismatch")
    version = kit_version()
    if plugin.get("version") != version:
        fail(f"plugin.json version {plugin.get('version')} does not match VERSION {version}")
    errors: list[str] = []

    def note(message: str) -> None:
        errors.append(message)

    skills = skill_dirs()
    if len(skills) != EXPECTED_SKILLS:
        note(f"expected {EXPECTED_SKILLS} skills, found {len(skills)}")
    for folder in skills:
        skill = folder / "SKILL.md"
        text = read_kit_text(skill)
        meta, body = split_frontmatter(text, skill)
        name = meta.get("name", "")
        description = meta.get("description", "")
        check_name(name, skill)
        if name != folder.name:
            note(f"{skill}: name '{name}' does not match folder '{folder.name}'")
        if not description or len(description) > 1024:
            note(f"{skill}: description missing or longer than 1024 characters")
        if description.startswith(("I ", "You ", "I'll")):
            note(f"{skill}: description must be third person")
        if "disable-model-invocation" in meta and name != "engineering-report":
            note(f"{skill}: disable-model-invocation is only used by engineering-report")
        lines = text.count("\n") + 1
        if lines > 500:
            note(f"{skill}: {lines} lines exceeds 500")
        if MARKER not in body:
            note(f"{skill}: missing kit marker")
        for token in ("reference.md", "examples.md"):
            if f"]({token})" in body and not (folder / token).exists():
                note(f"{skill}: links to missing {token}")

    for rule in sorted((ROOT / "rules").glob("*.mdc")):
        text = read_kit_text(rule)
        meta, body = split_frontmatter(text, rule)
        if "alwaysApply" not in meta:
            note(f"{rule}: alwaysApply is required")
        if not meta.get("description"):
            note(f"{rule}: description is required")
        if MARKER not in body:
            note(f"{rule}: missing kit marker")
        if meta.get("alwaysApply") == "true" and rule.name not in ALWAYS_RULES:
            note(f"{rule}: alwaysApply rule is not in the always-on set")
        if rule.name in ALWAYS_RULES and meta.get("alwaysApply") != "true":
            note(f"{rule}: core session rule must stay alwaysApply")

    agents = sorted((ROOT / "agents").glob("*.md"))
    if len(agents) != EXPECTED_AGENTS:
        note(f"expected {EXPECTED_AGENTS} agents, found {len(agents)}")
    for agent in agents:
        text = read_kit_text(agent)
        meta, body = split_frontmatter(text, agent)
        check_name(meta.get("name", ""), agent)
        if meta.get("name") != agent.stem:
            note(f"{agent}: name does not match filename")
        if not meta.get("description"):
            note(f"{agent}: description is required")
        if meta.get("model") != "inherit":
            note(f"{agent}: model must be inherit")
        if meta.get("readonly") not in {"true", "false"}:
            note(f"{agent}: readonly must be true or false")
        for heading in ("## Responsibilities", "## Boundaries", "## Inputs", "## Outputs"):
            if heading not in body:
                note(f"{agent}: missing '{heading}'")
        if MARKER not in body:
            note(f"{agent}: missing kit marker")

    known_rules = {p.name for p in (ROOT / "rules").glob("*.mdc")}
    for profile, spec in PROFILES.items():
        for rule in spec["rules"]:
            if rule not in known_rules:
                note(f"profile {profile} references missing rule {rule}")
        for extra in spec["extra_skills"]:
            if not (ROOT / "skills" / extra / "SKILL.md").exists():
                note(f"profile {profile} references missing skill {extra}")

    if errors:
        fail("Validation failed:\n- " + "\n- ".join(errors))
    print(f"Validated {len(skills)} skills, {len(list((ROOT / 'rules').glob('*.mdc')))} rules, {len(agents)} agents.")


def owned(path: Path) -> bool:
    if not path.exists():
        return False
    marker = path / ".kit-id"
    return marker.is_file() and read_kit_text(marker).strip() == KIT_ID


def ensure_owned_destination(path: Path) -> None:
    if path.exists() and not owned(path):
        fail(
            f"{path} exists and is not owned by {KIT_ID}. "
            "Refusing to replace it. Move it aside and run the installer again."
        )


def copy_ignore(directory: str, names: list[str]) -> set[str]:
    ignored = {".DS_Store", "__pycache__"}
    ignored.update(name for name in names if name.endswith((".pyc", ".pyo")))
    return ignored


def write_tree(source: Path, destination: Path) -> None:
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(source, destination, ignore=copy_ignore)


def default_cursor_home() -> Path:
    override = os.environ.get("CURSOR_HOME")
    if override:
        return Path(override)
    return Path.home() / ".cursor"


def cursor_search_paths() -> list[Path]:
    paths: list[Path] = []
    mac_app = Path("/Applications/Cursor.app")
    if mac_app.exists():
        paths.append(mac_app)
    local = os.environ.get("LOCALAPPDATA")
    if local:
        root = Path(local)
        paths.append(root / "Programs" / "cursor" / "Cursor.exe")
        paths.append(root / "Programs" / "Cursor" / "Cursor.exe")
    which = shutil.which("cursor")
    if which:
        paths.append(Path(which))
    return [path for path in paths if path.exists()]


def find_cursor(cursor_home: Path, search_paths: list[Path] | None) -> str | None:
    if cursor_home.exists():
        return str(cursor_home)
    paths = cursor_search_paths() if search_paths is None else search_paths
    for path in paths:
        if path.exists():
            return str(path)
    return None


def install_user(
    also_user_agents: bool,
    cursor_home: Path | None,
    force: bool,
    search_paths: list[Path] | None,
    dry_run: bool = False,
) -> None:
    validate()
    home = (cursor_home or default_cursor_home()).resolve()
    found = find_cursor(home, search_paths)
    if not found and not force:
        fail(
            "Cursor installation not found. Install Cursor and open it once, or rerun with --force. "
            f"Looked for {home} and the Cursor application on this machine."
        )
    if not found:
        print("Warning: Cursor was not detected. Installing anyway because --force was set.")
    refuse_original_kit(home)
    plugin_dest = home / "plugins" / "local" / KIT_ID
    skills_dest = home / "skills" / KIT_ID
    ensure_owned_destination(plugin_dest)
    ensure_owned_destination(skills_dest)
    if dry_run:
        print(f"Dry run: would install plugin to {plugin_dest}")
        print(f"Dry run: would install skills to {skills_dest}")
        print("Dry run: no files were written.")
        return
    plugin_dest.parent.mkdir(parents=True, exist_ok=True)
    skills_dest.parent.mkdir(parents=True, exist_ok=True)
    backup = backup_install(home)
    try:
        _write_cursor_install(home, plugin_dest, skills_dest, also_user_agents)
    except BaseException:
        restore_failed_cursor_install(home, backup)
        raise


def _write_cursor_install(
    home: Path,
    plugin_dest: Path,
    skills_dest: Path,
    also_user_agents: bool,
) -> None:
    if plugin_dest.exists():
        shutil.rmtree(plugin_dest)
    plugin_dest.mkdir(parents=True)
    for name in (".cursor-plugin", "rules", "agents"):
        write_tree(ROOT / name, plugin_dest / name)
    shutil.copy2(ROOT / "README.md", plugin_dest / "README.md")
    shutil.copy2(ROOT / "VERSION", plugin_dest / "VERSION")
    write_kit_text(plugin_dest / ".kit-id", KIT_ID + "\n")

    if skills_dest.exists():
        shutil.rmtree(skills_dest)
    shutil.copytree(ROOT / "skills", skills_dest, ignore=copy_ignore)
    for skill_name in disabled_capabilities(home):
        for skill_md in skills_dest.rglob("SKILL.md"):
            if skill_md.parent.name == skill_name:
                shutil.rmtree(skill_md.parent)
                print(f"Skipped disabled skill {skill_name}")
    shutil.copy2(ROOT / "VERSION", skills_dest / "VERSION")
    write_kit_text(skills_dest / ".kit-id", KIT_ID + "\n")

    installed: list[str] = []
    for folder in (plugin_dest, skills_dest):
        for path in folder.rglob("*"):
            if path.is_file():
                installed.append(path.relative_to(home).as_posix())

    if also_user_agents:
        agents_dest = home / "agents"
        agents_dest.mkdir(parents=True, exist_ok=True)
        copied = install_files((ROOT / "agents").glob("*.md"), agents_dest)
        print(f"User agents copied or updated: {copied}. Existing non-kit files were left in place.")
        print("If the plugin and the user agents folder both load, disable one copy. Prefer the plugin.")
        for path in agents_dest.glob("*.md"):
            if MARKER in read_kit_text(path, errors="replace"):
                installed.append(path.relative_to(home).as_posix())

    manifest = {
        "kit": KIT_ID,
        "version": kit_version(),
        "installedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "files": sorted(installed),
    }
    manifest_path = plugin_dest / "installed-manifest.json"
    write_kit_text(manifest_path, json.dumps(manifest, indent=2) + "\n")
    manifest["files"].append(manifest_path.relative_to(home).as_posix())
    manifest["files"] = sorted(set(manifest["files"]))
    write_kit_text(manifest_path, json.dumps(manifest, indent=2) + "\n")

    print(f"Plugin installed to {plugin_dest}")
    print(f"Skills installed to {skills_dest}")
    print("Skills were not copied into the plugin, so Cursor will not list them twice.")
    print("Project Intelligence is the project-intelligence skill. Reload Cursor, then open any repository.")
    if os.environ.get("KIT_INSTALL_PULL_HOOK") == "1":
        install_pull_hook()
    verify_install(home)


def install_pull_hook(repo: Path | None = None) -> None:
    repo = repo or ROOT
    git_dir = repo / ".git"
    if not git_dir.is_dir():
        return
    hooks = git_dir / "hooks"
    hooks.mkdir(parents=True, exist_ok=True)
    target = hooks / "post-merge"
    source = ROOT / "installer" / "post-merge"
    if target.exists() and MARKER not in read_kit_text(target, errors="replace"):
        print(f"SKIP {target} (exists and is not a kit hook)")
        return
    shutil.copy2(source, target)
    target.chmod(target.stat().st_mode | 0o111)
    print("git pull in this kit repository will not install the kit. Install only after explicit approval.")


def remove_pull_hook(repo: Path | None = None) -> None:
    target = (repo or ROOT) / ".git" / "hooks" / "post-merge"
    if not target.is_file():
        return
    if MARKER not in read_kit_text(target, errors="replace"):
        print(f"SKIP {target} (exists and is not a kit hook)")
        return
    target.unlink()
    print("Removed the git pull hook. Later pulls will not reinstall the kit.")


def install_files(files, destination: Path) -> int:
    destination.mkdir(parents=True, exist_ok=True)
    copied = 0
    for source in files:
        target = destination / source.name
        if target.exists() and MARKER not in read_kit_text(target, errors="replace"):
            print(f"SKIP {target} (exists and is not a kit file)")
            continue
        shutil.copy2(source, target)
        copied += 1
    return copied


def selected_skills(profile: str) -> list[Path]:
    spec = PROFILES[profile]
    folders = []
    for directory in spec["skill_dirs"]:
        base = ROOT / "skills" / directory
        folders.extend(sorted(p.parent for p in base.rglob("SKILL.md")))
    for extra in spec["extra_skills"]:
        folders.append(ROOT / "skills" / extra)
    unique = []
    seen = set()
    for folder in folders:
        if folder not in seen:
            seen.add(folder)
            unique.append(folder)
    return unique


def install_project(profile: str, target: Path) -> None:
    if profile not in PROFILES:
        fail(f"Unknown profile '{profile}'. Choose: {', '.join(PROFILES)}")
    if not target.is_dir():
        fail(f"Target is not a directory: {target}")
    original_rule = target / ".cursor" / "rules" / "engineering-workflow.mdc"
    if original_rule.is_file() and "kit:mohamed-senior-engineering-kit" in read_kit_text(original_rule, errors="replace"):
        fail("The original kit is already installed in this project and would load twice.")
    validate()
    cursor = target / ".cursor"
    snapshot = snapshot_project_kit(cursor)
    try:
        copied = 0
        for folder in selected_skills(profile):
            destination = cursor / "skills" / folder.name
            if destination.exists():
                skill = destination / "SKILL.md"
                if not skill.exists() or MARKER not in read_kit_text(skill, errors="replace"):
                    print(f"SKIP {destination} (exists and is not a kit skill)")
                    continue
                shutil.rmtree(destination)
            shutil.copytree(folder, destination, ignore=copy_ignore)
            copied += 1
        copied += install_files(
            (ROOT / "rules" / name for name in PROFILES[profile]["rules"]),
            cursor / "rules",
        )
        copied += install_files((ROOT / "agents").glob("*.md"), cursor / "agents")
    except BaseException:
        restore_project_kit(cursor, snapshot)
        print("Project install failed. Previous kit files in this project were restored.")
        raise
    finally:
        shutil.rmtree(snapshot, ignore_errors=True)
    print(f"Installed profile '{profile}' into {cursor} ({copied} files or skills).")
    print("Existing files without the kit marker were left unchanged.")


def kit_marked_file(path: Path) -> bool:
    return path.is_file() and MARKER in read_kit_text(path, errors="replace")


def snapshot_project_kit(cursor: Path) -> Path:
    snapshot = Path(tempfile.mkdtemp(prefix="mamdouh-kit-project-"))
    skills = cursor / "skills"
    if skills.is_dir():
        for folder in skills.iterdir():
            if folder.is_dir() and kit_marked_file(folder / "SKILL.md"):
                shutil.copytree(folder, snapshot / "skills" / folder.name, ignore=copy_ignore)
    for kind in ("rules", "agents"):
        folder = cursor / kind
        if not folder.is_dir():
            continue
        for path in folder.iterdir():
            if kit_marked_file(path):
                destination = snapshot / kind
                destination.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, destination / path.name)
    return snapshot


def restore_project_kit(cursor: Path, snapshot: Path) -> None:
    skills = cursor / "skills"
    kit_skill_names = {path.parent.name for path in (ROOT / "skills").rglob("SKILL.md")}
    if skills.is_dir():
        for folder in list(skills.iterdir()):
            skill = folder / "SKILL.md"
            partial = folder.name in kit_skill_names and not skill.exists()
            if folder.is_dir() and (kit_marked_file(skill) or partial):
                shutil.rmtree(folder)
    for kind in ("rules", "agents"):
        folder = cursor / kind
        if folder.is_dir():
            for path in list(folder.iterdir()):
                if kit_marked_file(path):
                    path.unlink()
    if (snapshot / "skills").is_dir():
        skills.mkdir(parents=True, exist_ok=True)
        for folder in (snapshot / "skills").iterdir():
            shutil.copytree(folder, skills / folder.name, ignore=copy_ignore)
    for kind in ("rules", "agents"):
        source = snapshot / kind
        if not source.is_dir():
            continue
        destination = cursor / kind
        destination.mkdir(parents=True, exist_ok=True)
        for path in source.iterdir():
            shutil.copy2(path, destination / path.name)


def verify_install(cursor_home: Path) -> None:
    home = cursor_home.resolve()
    plugin = home / "plugins" / "local" / KIT_ID
    skills = home / "skills" / KIT_ID
    errors: list[str] = []
    if not owned(plugin):
        errors.append(f"plugin missing or not owned: {plugin}")
    if not owned(skills):
        errors.append(f"skills missing or not owned: {skills}")
    manifest_path = plugin / "installed-manifest.json"
    if not manifest_path.is_file():
        errors.append("installed-manifest.json is missing")
    else:
        data = json.loads(read_kit_text(manifest_path))
        if data.get("kit") != KIT_ID:
            errors.append("manifest kit id does not match")
        if data.get("version") != kit_version():
            errors.append(
                f"manifest version {data.get('version')} does not match {kit_version()}"
            )
        for relative in data.get("files", []):
            path = home / relative
            if not path.is_file() and path != manifest_path:
                errors.append(f"manifest lists missing file {relative}")
    discover = skills / "global" / "project-intelligence" / "discover.py"
    skill = skills / "global" / "project-intelligence" / "SKILL.md"
    if not discover.is_file():
        errors.append("Project Intelligence script is missing")
    if not skill.is_file():
        errors.append("Project Intelligence skill is missing")
    if errors:
        fail("Verification failed:\n- " + "\n- ".join(errors))
    print(f"Verified {KIT_ID} {kit_version()} at {home}")


def uninstall_user(cursor_home: Path | None) -> None:
    home = (cursor_home or default_cursor_home()).resolve()
    targets = [
        home / "plugins" / "local" / KIT_ID,
        home / "skills" / KIT_ID,
    ]
    for path in targets:
        if not path.exists():
            print(f"Not installed: {path}")
            continue
        if not owned(path):
            fail(f"Refusing to delete {path}; it is not marked as this kit.")
        shutil.rmtree(path)
        print(f"Removed {path}")
    agents = home / "agents"
    if agents.is_dir():
        for path in agents.glob("*.md"):
            if MARKER in read_kit_text(path, errors="replace"):
                path.unlink()
                print(f"Removed {path}")
    if os.environ.get("KIT_INSTALL_PULL_HOOK") == "1":
        remove_pull_hook()


def refuse_original_kit(home: Path) -> None:
    candidates = [
        home / "plugins" / "local" / ORIGINAL_KIT_ID,
        home / "skills" / ORIGINAL_KIT_ID,
    ]
    present = [str(path) for path in candidates if path.exists()]
    if present:
        fail(
            "The original kit is already installed and would load twice with this kit. "
            "Remove the original kit first. Found: " + ", ".join(present)
        )


def restore_failed_cursor_install(home: Path, backup: Path | None) -> None:
    plugin = home / "plugins" / "local" / KIT_ID
    skills = home / "skills" / KIT_ID
    for path in (plugin, skills):
        if path.exists():
            shutil.rmtree(path)
    if backup is None:
        agents = home / "agents"
        if agents.is_dir():
            for path in agents.glob("*.md"):
                if MARKER in read_kit_text(path, errors="replace"):
                    path.unlink()
        print("Install failed. Partial kit files were removed.")
        return
    if (backup / "plugin").is_dir():
        plugin.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(backup / "plugin", plugin)
    if (backup / "skills").is_dir():
        skills.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(backup / "skills", skills)
    restore_kit_agents(home, backup)
    print(f"Install failed. Restored the previous kit from {backup}")


def backup_root(home: Path) -> Path:
    return home / "mamdouh-engineering-kit-backups"


def backup_install(home: Path) -> Path | None:
    plugin = home / "plugins" / "local" / KIT_ID
    skills = home / "skills" / KIT_ID
    agents = home / "agents"
    has_agents = agents.is_dir() and any(
        MARKER in read_kit_text(path, errors="replace") for path in agents.glob("*.md")
    )
    if not plugin.exists() and not skills.exists() and not has_agents:
        return None
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    destination = backup_root(home) / stamp
    suffix = 1
    while destination.exists():
        destination = backup_root(home) / f"{stamp}-{suffix}"
        suffix += 1
    destination.mkdir(parents=True)
    if plugin.exists():
        shutil.copytree(plugin, destination / "plugin", ignore=copy_ignore)
    if skills.exists():
        shutil.copytree(skills, destination / "skills", ignore=copy_ignore)
    agents = home / "agents"
    if agents.is_dir():
        copied = False
        for path in agents.glob("*.md"):
            if MARKER in read_kit_text(path, errors="replace"):
                agent_backup = destination / "agents"
                agent_backup.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, agent_backup / path.name)
                copied = True
        if copied:
            print(f"Backed up kit agents from {agents}")
    print(f"Backup written to {destination}")
    return destination


def rollback_install(cursor_home: Path | None) -> None:
    home = (cursor_home or default_cursor_home()).resolve()
    root = backup_root(home)
    if not root.is_dir():
        fail(f"No backup directory at {root}")
    backups = sorted(path for path in root.iterdir() if path.is_dir())
    if not backups:
        fail(f"No backups in {root}")
    latest = backups[-1]
    plugin = home / "plugins" / "local" / KIT_ID
    skills = home / "skills" / KIT_ID
    if plugin.exists():
        if not owned(plugin):
            fail(f"Refusing to replace {plugin}; it is not marked as this kit.")
        shutil.rmtree(plugin)
    if skills.exists():
        if not owned(skills):
            fail(f"Refusing to replace {skills}; it is not marked as this kit.")
        shutil.rmtree(skills)
    if (latest / "plugin").is_dir():
        plugin.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(latest / "plugin", plugin)
    if (latest / "skills").is_dir():
        skills.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(latest / "skills", skills)
    restore_kit_agents(home, latest)
    print(f"Rolled back to {latest}")


def restore_kit_agents(home: Path, backup: Path) -> None:
    agents = home / "agents"
    if agents.is_dir():
        for path in agents.glob("*.md"):
            if MARKER in read_kit_text(path, errors="replace"):
                path.unlink()
    source = backup / "agents"
    if not source.is_dir():
        return
    agents.mkdir(parents=True, exist_ok=True)
    for path in source.glob("*.md"):
        shutil.copy2(path, agents / path.name)


def health(cursor_home: Path | None, codex_home: Path | None, agents_home: Path | None) -> None:
    home = (cursor_home or default_cursor_home()).resolve()
    plugin = home / "plugins" / "local" / KIT_ID
    skills = home / "skills" / KIT_ID
    print(f"Cursor plugin: {'present' if owned(plugin) else 'absent'}")
    print(f"Cursor skills: {'present' if owned(skills) else 'absent'}")
    codex = (codex_home or Path.home() / ".codex").resolve()
    agents = (agents_home or Path.home() / ".agents").resolve()
    codex_agents = codex / "AGENTS.md"
    print(f"Codex AGENTS.md: {'present' if codex_agents.is_file() else 'absent'}")
    kit_skills = agents / "skills" / KIT_ID
    print(f"Codex skills: {'present' if owned(kit_skills) else 'absent'}")
    if owned(plugin) and owned(skills):
        verify_install(home)


def capability_path(home: Path) -> Path:
    return home / "mamdouh-engineering-kit-capabilities.json"


def set_capability(cursor_home: Path | None, name: str, enabled: bool) -> None:
    home = (cursor_home or default_cursor_home()).resolve()
    path = capability_path(home)
    data = {"disabled": []}
    if path.is_file():
        data = json.loads(read_kit_text(path))
    disabled = set(data.get("disabled", []))
    if enabled:
        disabled.discard(name)
    else:
        disabled.add(name)
    home.mkdir(parents=True, exist_ok=True)
    write_kit_text(path, json.dumps({"disabled": sorted(disabled)}, indent=2) + "\n")
    print(f"{'Enabled' if enabled else 'Disabled'} {name}. Reinstall to apply skill changes.")


def disabled_capabilities(home: Path) -> set[str]:
    path = capability_path(home)
    if not path.is_file():
        return set()
    data = json.loads(read_kit_text(path))
    return set(data.get("disabled", []))


MEMORY_EQUIVALENTS = {
    "HANDOFF.md": ("HANDOFF.md", "docs/HANDOFF.md"),
    "TASKS.md": ("TASKS.md", "docs/TASKS.md"),
    "DECISIONS.md": ("DECISIONS.md", "docs/DECISIONS.md"),
    "TEST_STATUS.md": ("TEST_STATUS.md", "docs/TEST_STATUS.md"),
    "PROJECT_MAP.md": (
        "PROJECT_MAP.md",
        "docs/PROJECT_MAP.md",
        "docs/project-context/projects.md",
        "Documentation/REPOSITORY_MAP.md",
    ),
    "BUSINESS_RULES.md": (
        "BUSINESS_RULES.md",
        "docs/BUSINESS_RULES.md",
        "docs/project-context/business-domains.md",
        "docs/project-context/business-workflows.md",
    ),
}


def existing_equivalent(target: Path, name: str) -> Path | None:
    for relative in MEMORY_EQUIVALENTS[name]:
        path = target / relative
        if path.is_file():
            return path
    return None


def init_project(target: Path) -> None:
    if not target.is_dir():
        fail(f"Target is not a directory: {target}")
    agents = target / "AGENTS.md"
    if agents.exists():
        print(f"KEEP {agents}")
    else:
        shutil.copy2(ROOT / "templates" / "project-AGENTS.md", agents)
        print(f"WRITE {agents}")
    memory = target / "docs" / "kit-memory"
    for name in MEMORY_EQUIVALENTS:
        destination = memory / name
        if destination.exists():
            print(f"KEEP {destination}")
            continue
        equivalent = existing_equivalent(target, name)
        if equivalent is not None:
            print(f"REUSE {equivalent}")
            continue
        memory.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / "templates" / "kit-memory" / name, destination)
        print(f"WRITE {destination}")


def install_codex(codex_home: Path | None, agents_home: Path | None, dry_run: bool) -> None:
    validate()
    codex = (codex_home or Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))).resolve()
    agents = (agents_home or Path.home() / ".agents").resolve()
    skills_dest = agents / "skills" / KIT_ID
    agents_file = codex / "AGENTS.md"
    original_skills = agents / "skills" / ORIGINAL_KIT_ID
    if original_skills.exists():
        fail(
            "The original kit skills are already installed for Codex and would load twice. "
            f"Remove {original_skills} first."
        )
    if dry_run:
        print(f"Dry run: would write {agents_file} only when it is absent or kit-owned")
        print(f"Dry run: would install skills to {skills_dest}")
        print("Dry run: config.toml is not modified.")
        return
    ensure_owned_destination(skills_dest)
    agents_existed = agents_file.exists()
    agents_owned_before = agents_existed and MARKER in read_kit_text(agents_file, errors="replace")
    skills_existed = skills_dest.exists()
    skills_owned_before = owned(skills_dest)
    backup = backup_codex(codex, agents)
    try:
        body = read_kit_text(ROOT / "templates" / "codex-AGENTS.md")
        marked = f"<!-- {MARKER} -->\n\n{body}"
        if agents_file.exists():
            text = read_kit_text(agents_file, errors="replace")
            if MARKER not in text:
                print(f"KEEP {agents_file} (existing Codex instructions were left unchanged)")
            else:
                write_kit_text(agents_file, marked)
                print(f"WRITE {agents_file}")
        else:
            codex.mkdir(parents=True, exist_ok=True)
            write_kit_text(agents_file, marked)
            print(f"WRITE {agents_file}")
        if skills_dest.exists():
            shutil.rmtree(skills_dest)
        skills_dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(ROOT / "skills", skills_dest, ignore=copy_ignore)
        write_kit_text(skills_dest / ".kit-id", KIT_ID + "\n")
    except BaseException:
        restore_failed_codex_install(
            codex,
            agents,
            backup,
            skills_existed,
            skills_owned_before,
            agents_existed,
            agents_owned_before,
        )
        raise
    print(f"Codex skills installed to {skills_dest}")
    print("Did not modify config.toml.")


def restore_failed_codex_install(
    codex: Path,
    agents: Path,
    backup: Path | None,
    skills_existed: bool,
    skills_owned_before: bool,
    agents_existed: bool,
    agents_owned_before: bool,
) -> None:
    skills = agents / "skills" / KIT_ID
    agents_file = codex / "AGENTS.md"
    foreign_skills = skills_existed and not skills_owned_before
    if skills.exists() and not foreign_skills:
        shutil.rmtree(skills)
    if backup is not None and (backup / "skills").is_dir() and not skills.exists():
        skills.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(backup / "skills", skills)
    if agents_owned_before and backup is not None and (backup / "AGENTS.md").is_file():
        if not agents_file.exists() or MARKER in read_kit_text(agents_file, errors="replace"):
            shutil.copy2(backup / "AGENTS.md", agents_file)
    elif (
        not agents_existed
        and agents_file.is_file()
        and MARKER in read_kit_text(agents_file, errors="replace")
    ):
        agents_file.unlink()
    print("Codex install failed. Existing user files were left in place.")


def codex_backup_root(codex: Path) -> Path:
    return codex / "mamdouh-engineering-kit-backups"


def backup_codex(codex: Path, agents: Path) -> Path | None:
    skills = agents / "skills" / KIT_ID
    agents_file = codex / "AGENTS.md"
    owned_agents = agents_file.is_file() and MARKER in read_kit_text(agents_file, errors="replace")
    owned_skills = owned(skills)
    if not owned_skills and not owned_agents:
        return None
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    destination = codex_backup_root(codex) / stamp
    suffix = 1
    while destination.exists():
        destination = codex_backup_root(codex) / f"{stamp}-{suffix}"
        suffix += 1
    destination.mkdir(parents=True)
    if owned_skills:
        shutil.copytree(skills, destination / "skills", ignore=copy_ignore)
    if owned_agents:
        shutil.copy2(agents_file, destination / "AGENTS.md")
    print(f"Codex backup written to {destination}")
    return destination


def uninstall_codex(codex_home: Path | None, agents_home: Path | None) -> None:
    codex = (codex_home or Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))).resolve()
    agents = (agents_home or Path.home() / ".agents").resolve()
    skills = agents / "skills" / KIT_ID
    if skills.exists():
        if not owned(skills):
            fail(f"Refusing to delete {skills}; it is not marked as this kit.")
        shutil.rmtree(skills)
        print(f"Removed {skills}")
    else:
        print(f"Not installed: {skills}")
    agents_file = codex / "AGENTS.md"
    if agents_file.is_file() and MARKER in read_kit_text(agents_file, errors="replace"):
        agents_file.unlink()
        print(f"Removed {agents_file}")
    elif agents_file.is_file():
        print(f"KEEP {agents_file}")
    print("Did not modify config.toml.")


def rollback_codex(codex_home: Path | None, agents_home: Path | None) -> None:
    codex = (codex_home or Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))).resolve()
    agents = (agents_home or Path.home() / ".agents").resolve()
    root = codex_backup_root(codex)
    if not root.is_dir():
        fail(f"No Codex backup directory at {root}")
    backups = sorted(path for path in root.iterdir() if path.is_dir())
    if not backups:
        fail(f"No Codex backups in {root}")
    latest = backups[-1]
    skills = agents / "skills" / KIT_ID
    if skills.exists():
        if not owned(skills):
            fail(f"Refusing to replace {skills}; it is not marked as this kit.")
        shutil.rmtree(skills)
    if (latest / "skills").is_dir():
        skills.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(latest / "skills", skills)
    agents_file = codex / "AGENTS.md"
    if (latest / "AGENTS.md").is_file():
        if agents_file.exists() and MARKER not in read_kit_text(agents_file, errors="replace"):
            fail(f"Refusing to replace {agents_file}; it is not marked as this kit.")
        shutil.copy2(latest / "AGENTS.md", agents_file)
    print(f"Rolled back Codex files to {latest}")
    print("Did not modify config.toml.")


CLAUDE_DIFF_AGENTS = {"independent-code-reviewer", "security-reviewer"}
CLAUDE_AGENT_SKILLS = {"performance-reviewer": "performance-engineer, frontend-performance"}


def claude_text(text: str) -> str:
    for old, new in (
        (f".cursor/skills/{KIT_ID}/global/", ".claude/skills/"),
        (f".cursor\\skills\\{KIT_ID}\\global\\", ".claude\\skills\\"),
        (".cursor/skills/", ".claude/skills/"),
        ("Cursor", "Claude Code"),
    ):
        text = text.replace(old, new)
    return text


def stage_claude(stage: Path) -> None:
    for kind in ("skills", "agents", "rules"):
        (stage / kind).mkdir()
    rules = read_kit_text(ROOT / "templates" / "codex-AGENTS.md")
    write_kit_text(stage / "rules" / f"{KIT_ID}.md",
                   rules.replace("`AGENTS.md`", "`CLAUDE.md`, `AGENTS.md`"))
    for source in skill_dirs():
        dest = stage / "skills" / source.name
        shutil.copytree(source, dest, ignore=copy_ignore)
        write_kit_text(dest / ".kit-id", KIT_ID + "\n")
        for path in dest.rglob("*.md"):
            write_kit_text(path, claude_text(read_kit_text(path)))
    for source in (ROOT / "agents").glob("*.md"):
        meta, body = split_frontmatter(read_kit_text(source), source)
        body = claude_text(body)
        name = meta["name"]
        tools = "tools: Read, Grep, Glob\n" if meta["readonly"] == "true" else ""
        if name in CLAUDE_DIFF_AGENTS:
            tools = "tools: Read, Grep, Glob, Bash\n"
            body += "\nUse Bash only for read-only git commands (`git status`, `git diff`, `git log`, `git show`).\n"
        if name in CLAUDE_AGENT_SKILLS:
            tools += f"skills: {CLAUDE_AGENT_SKILLS[name]}\n"
        write_kit_text(stage / "agents" / source.name,
                       f"---\nname: {meta['name']}\ndescription: {json.dumps(meta['description'])}\n"
                       f"model: inherit\n{tools}---\n{body}")


def manage_claude(config: Path | None, uninstall: bool, dry_run: bool) -> None:
    validate()
    home = (config or Path(os.getenv("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")).resolve()
    paths = [Path("skills") / p.name for p in skill_dirs()]
    paths.extend(Path("agents") / p.name for p in (ROOT / "agents").glob("*.md"))
    paths.append(Path("rules") / f"{KIT_ID}.md")
    changes = []
    for rel in paths:
        dest = home / rel
        if dest.parent.is_symlink() or dest.is_symlink() or dest.parent.resolve() != dest.parent:
            fail(f"Refusing linked Claude destination: {dest}")
        if dest.exists():
            if not (owned(dest) if rel.parent.name == "skills" else kit_marked_file(dest)):
                if uninstall:
                    continue
                fail(f"Refusing to replace unrelated Claude content: {dest}")
        elif uninstall:
            continue
        changes.append(rel)
    action = "remove" if uninstall else "install"
    if dry_run or not changes:
        print(f"Claude Code {action} preview: {len(changes)} entries in {home}")
        return
    home.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(dir=home, prefix=".kit-"))
    applied = []
    try:
        if not uninstall:
            stage_claude(work)
        for rel in changes:
            dest = home / rel
            backup = work / "previous" / rel
            dest.parent.mkdir(exist_ok=True)
            if dest.exists():
                backup.parent.mkdir(parents=True, exist_ok=True)
                dest.rename(backup)
            applied.append(rel)
            if not uninstall:
                (work / rel).rename(dest)
    except BaseException:
        for rel in reversed(applied):
            dest = home / rel
            backup = work / "previous" / rel
            if not uninstall and not (work / rel).exists():
                dest.rename(work / rel)
            if backup.exists():
                backup.rename(dest)
        shutil.rmtree(work)
        raise
    shutil.rmtree(work)
    print(f"Claude Code {action} complete: {len(changes)} entries in {home}")


def add_install_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--also-user-agents",
        action="store_true",
        help="Also copy agents into the Cursor user agents folder. Off by default to avoid duplicates.",
    )
    parser.add_argument("--cursor-home", type=Path, help="Cursor config directory. Defaults to ~/.cursor.")
    parser.add_argument("--force", action="store_true", help="Install even when Cursor is not detected.")
    parser.add_argument(
        "--no-cursor-search",
        action="store_true",
        help="Do not look for the Cursor application. Used to test a missing installation.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print install destinations and write nothing.",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate and install the engineering kit")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate")
    for name in ("install", "install-macos"):
        add_install_arguments(sub.add_parser(name))
    project = sub.add_parser("install-project")
    project.add_argument("--profile", choices=sorted(PROFILES), required=True)
    project.add_argument("target", type=Path)
    for name in ("uninstall", "uninstall-macos"):
        uninstall = sub.add_parser(name)
        uninstall.add_argument("--cursor-home", type=Path)
    verify = sub.add_parser("verify")
    verify.add_argument("--cursor-home", type=Path, required=True)
    health_parser = sub.add_parser("health")
    health_parser.add_argument("--cursor-home", type=Path)
    health_parser.add_argument("--codex-home", type=Path)
    health_parser.add_argument("--agents-home", type=Path)
    rollback = sub.add_parser("rollback")
    rollback.add_argument("--cursor-home", type=Path)
    init = sub.add_parser("init-project")
    init.add_argument("target", type=Path)
    for command in ("install-claude", "uninstall-claude"):
        claude = sub.add_parser(command)
        claude.add_argument("--claude-home", type=Path)
        claude.add_argument("--dry-run", action="store_true")
    codex = sub.add_parser("install-codex")
    codex.add_argument("--codex-home", type=Path)
    codex.add_argument("--agents-home", type=Path)
    codex.add_argument("--dry-run", action="store_true")
    codex_uninstall = sub.add_parser("uninstall-codex")
    codex_uninstall.add_argument("--codex-home", type=Path)
    codex_uninstall.add_argument("--agents-home", type=Path)
    codex_rollback = sub.add_parser("rollback-codex")
    codex_rollback.add_argument("--codex-home", type=Path)
    codex_rollback.add_argument("--agents-home", type=Path)
    capability = sub.add_parser("capability")
    capability.add_argument("action", choices=("enable", "disable"))
    capability.add_argument("name")
    capability.add_argument("--cursor-home", type=Path)
    args = parser.parse_args()
    if args.command == "validate":
        validate()
    elif args.command in {"install", "install-macos"}:
        search = [] if args.no_cursor_search else None
        install_user(args.also_user_agents, args.cursor_home, args.force, search, args.dry_run)
    elif args.command == "install-project":
        install_project(args.profile, args.target.resolve())
    elif args.command in {"uninstall", "uninstall-macos"}:
        uninstall_user(args.cursor_home)
    elif args.command == "verify":
        verify_install(args.cursor_home.resolve())
    elif args.command == "health":
        health(args.cursor_home, args.codex_home, args.agents_home)
    elif args.command == "rollback":
        rollback_install(args.cursor_home)
    elif args.command == "init-project":
        init_project(args.target.resolve())
    elif args.command in ("install-claude", "uninstall-claude"):
        manage_claude(args.claude_home, args.command == "uninstall-claude", args.dry_run)
    elif args.command == "install-codex":
        install_codex(args.codex_home, args.agents_home, args.dry_run)
    elif args.command == "uninstall-codex":
        uninstall_codex(args.codex_home, args.agents_home)
    elif args.command == "rollback-codex":
        rollback_codex(args.codex_home, args.agents_home)
    elif args.command == "capability":
        set_capability(args.cursor_home, args.name, args.action == "enable")


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        sys.exit(1)
