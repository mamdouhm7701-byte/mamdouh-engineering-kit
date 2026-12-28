#!/usr/bin/env python3
"""Installer tests. They use a temporary Cursor home and do not touch the real one."""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "scripts" / "kit.py"
PYTHON = sys.executable
KIT_ID = "mamdouh-engineering-kit"


def run_kit(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [PYTHON, str(KIT), *args],
        text=True,
        capture_output=True,
        check=False,
    )


def load_kit_module():
    spec = importlib.util.spec_from_file_location("kit", KIT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class ClaudeInstallerTests(unittest.TestCase):
    def test_claude_lifecycle(self):
        kit = load_kit_module()
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / ".claude"
            kit.manage_claude(home, False, True)
            self.assertFalse(home.exists())
            home.mkdir()
            user = home / "CLAUDE.md"
            user.write_text("personal")
            reviewer = home / "agents/independent-code-reviewer.md"
            reviewer.parent.mkdir()
            reviewer.write_text("mine")
            with self.assertRaises(SystemExit):
                kit.manage_claude(home, False, False)
            self.assertFalse((home / "skills").exists())
            self.assertEqual(reviewer.read_text(), "mine")
            reviewer.unlink()
            for _ in range(2):
                kit.manage_claude(home, False, False)
            self.assertIn("tools: Read, Grep, Glob, Bash\n", kit.read_kit_text(reviewer))
            perf = kit.read_kit_text(home / "agents/performance-reviewer.md")
            self.assertIn("skills: performance-engineer, frontend-performance\n", perf)
            self.assertNotIn("Bash", perf)
            for doc in home.glob("skills/**/*.md"):
                text = kit.read_kit_text(doc)
                self.assertNotIn(".cursor/skills", text, doc)
                self.assertNotIn("Cursor", text, doc)
            self.assertEqual(len(list(home.glob("skills/*/SKILL.md"))), len(kit.skill_dirs()))
            discovery = home / "skills/project-intelligence"
            self.assertTrue((discovery / "discover.py").is_file())
            self.assertNotIn(".cursor/", kit.read_kit_text(discovery / "SKILL.md"))
            rule = home / "rules" / f"{KIT_ID}.md"
            self.assertIn("CLAUDE.md", kit.read_kit_text(rule))
            reviewer.write_text("personal")
            kit.manage_claude(home, True, False)
            self.assertFalse(rule.exists())
            self.assertFalse(discovery.exists())
            self.assertEqual(reviewer.read_text(), user.read_text())


class InstallerTests(unittest.TestCase):
    def test_validate(self) -> None:
        result = run_kit("validate")
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
        self.assertIn("Validated", result.stdout)

    def test_kit_text_io_uses_utf8_on_cp1252_unsafe_bytes(self) -> None:
        """Windows locale decode must not break install validate on curly quotes."""
        skill = ROOT / "skills" / "global" / "deep-project-intelligence" / "SKILL.md"
        raw = skill.read_bytes()
        with self.assertRaises(UnicodeDecodeError):
            raw.decode("cp1252")
        module = load_kit_module()
        text = module.read_kit_text(skill)
        self.assertIn("\u201cglobal\u201d", text)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "marker.txt"
            module.write_kit_text(path, "kit:\u201cprobe\u201d\n")
            self.assertEqual(path.read_bytes(), "kit:\u201cprobe\u201d\n".encode("utf-8"))

    def test_missing_cursor_installation(self) -> None:
        missing = Path(tempfile.mkdtemp()) / "absent-cursor"
        self.addCleanup(lambda: shutil.rmtree(missing.parent, ignore_errors=True))
        result = run_kit("install", "--cursor-home", str(missing), "--no-cursor-search")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Cursor installation not found", result.stderr)
        self.assertFalse(missing.exists())

    def test_fresh_reinstall_upgrade_and_uninstall(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp) / "cursor"
            home.mkdir()
            other = home / "plugins" / "local" / "someone-else"
            other.mkdir(parents=True)
            (other / "keep.txt").write_text("keep")
            user_skill = home / "skills" / "personal-skill"
            user_skill.mkdir(parents=True)
            (user_skill / "SKILL.md").write_text("---\nname: personal-skill\n---\n")

            fresh = run_kit("install", "--cursor-home", str(home), "--no-cursor-search")
            self.assertEqual(fresh.returncode, 0, fresh.stderr or fresh.stdout)
            self.assertIn("Verified", fresh.stdout)
            plugin = home / "plugins" / "local" / KIT_ID
            skills = home / "skills" / KIT_ID
            self.assertEqual((plugin / ".kit-id").read_text().strip(), KIT_ID)
            manifest = json.loads((plugin / "installed-manifest.json").read_text())
            self.assertEqual(manifest["version"], "1.2.1")
            self.assertTrue((skills / "global" / "project-intelligence" / "discover.py").is_file())
            self.assertEqual((other / "keep.txt").read_text(), "keep")
            self.assertTrue((user_skill / "SKILL.md").is_file())

            again = run_kit("install", "--cursor-home", str(home), "--no-cursor-search")
            self.assertEqual(again.returncode, 0, again.stderr or again.stdout)

            (plugin / "stale.txt").write_text("stale")
            upgraded = run_kit("install", "--cursor-home", str(home), "--no-cursor-search")
            self.assertEqual(upgraded.returncode, 0, upgraded.stderr or upgraded.stdout)
            self.assertFalse((plugin / "stale.txt").exists())
            self.assertEqual(
                json.loads((plugin / "installed-manifest.json").read_text())["version"],
                "1.2.1",
            )

            agents = home / "agents"
            agents.mkdir(parents=True)
            (agents / "custom.md").write_text("not a kit file\n")
            copied = run_kit(
                "install",
                "--cursor-home",
                str(home),
                "--no-cursor-search",
                "--also-user-agents",
            )
            self.assertEqual(copied.returncode, 0, copied.stderr or copied.stdout)
            self.assertTrue((agents / "principal-tech-lead.md").is_file())
            self.assertTrue((agents / "custom.md").is_file())

            removed = run_kit("uninstall", "--cursor-home", str(home))
            self.assertEqual(removed.returncode, 0, removed.stderr or removed.stdout)
            self.assertFalse(plugin.exists())
            self.assertFalse(skills.exists())
            self.assertFalse((agents / "principal-tech-lead.md").exists())
            self.assertTrue((agents / "custom.md").is_file())
            self.assertEqual((other / "keep.txt").read_text(), "keep")
            self.assertTrue((user_skill / "SKILL.md").is_file())

    def test_refuses_unowned_destination(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp) / "cursor"
            plugin = home / "plugins" / "local" / KIT_ID
            plugin.mkdir(parents=True)
            (plugin / "README.md").write_text("user owned")
            result = run_kit("install", "--cursor-home", str(home), "--no-cursor-search")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("not owned", result.stderr)
            self.assertEqual((plugin / "README.md").read_text(), "user owned")

    def test_project_install_keeps_foreign_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp) / "app"
            foreign = repo / ".cursor" / "skills" / "local-skill"
            foreign.mkdir(parents=True)
            (foreign / "SKILL.md").write_text("local skill without the kit marker\n")
            result = run_kit("install-project", "--profile", "core", str(repo))
            self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
            installed = repo / ".cursor" / "skills" / "project-intelligence" / "discover.py"
            self.assertTrue(installed.is_file())
            self.assertEqual((foreign / "SKILL.md").read_text(), "local skill without the kit marker\n")
            rule = (repo / ".cursor" / "rules" / "engineering-workflow.mdc").read_text()
            self.assertIn("kit:mamdouh-engineering-kit", rule)

    def test_pull_hook_installs_and_leaves_a_foreign_hook(self) -> None:
        spec = importlib.util.spec_from_file_location("kit", KIT)
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            hooks = repo / ".git" / "hooks"
            hooks.mkdir(parents=True)
            foreign = hooks / "post-merge"
            foreign.write_text("#!/bin/sh\necho mine\n")
            module.install_pull_hook(repo)
            self.assertEqual(foreign.read_text(), "#!/bin/sh\necho mine\n")
            foreign.unlink()
            module.install_pull_hook(repo)
            text = foreign.read_text()
            self.assertIn("kit:mamdouh-engineering-kit", text)
            self.assertTrue(os.access(foreign, os.X_OK))
            module.remove_pull_hook(repo)
            self.assertFalse(foreign.exists())
        hook = (ROOT / "installer" / "post-merge").read_text()
        self.assertIn("kit:mamdouh-engineering-kit", hook)
        self.assertIn("KIT_INSTALL_PULL_HOOK", (ROOT / "installer" / "install.sh").read_text())
        self.assertIn("KIT_INSTALL_PULL_HOOK", (ROOT / "installer" / "install.ps1").read_text())

    def test_install_scripts_show_banner(self) -> None:
        banner = (ROOT / "installer" / "banner.txt").read_text()
        self.assertIn("ENGINEERING KIT", banner)
        self.assertIn("by Mo Elshaer", banner)
        self.assertIn("banner.txt", (ROOT / "installer" / "install.sh").read_text())
        self.assertIn("banner.txt", (ROOT / "installer" / "install.ps1").read_text())
        self.assertNotIn("banner.txt", (ROOT / "installer" / "uninstall.sh").read_text())
        self.assertNotIn("banner.txt", (ROOT / "installer" / "uninstall.ps1").read_text())

    def test_windows_scripts_parse_when_powershell_exists(self) -> None:
        pwsh = shutil.which("pwsh")
        if not pwsh and sys.platform == "linux" and shutil.which("wslpath"):
            pwsh = shutil.which("pwsh.exe")
        self.assertTrue(pwsh, "PowerShell 7 is required to validate the installer scripts")
        for name in ("install.ps1", "uninstall.ps1"):
            path = str(ROOT / "installer" / name)
            if sys.platform == "linux" and pwsh.endswith(".exe"):
                path = subprocess.check_output(["wslpath", "-w", path], text=True).strip()
            result = subprocess.run(
                [
                    pwsh,
                    "-NoProfile",
                    "-Command",
                    "[Console]::InputEncoding = [Text.Encoding]::UTF8; $errors = $null; [void][System.Management.Automation.Language.Parser]::ParseFile([Console]::ReadLine(), [ref]$null, [ref]$errors); if ($errors) { $errors | Out-String; exit 1 }",
                ],
                input=path + "\n", encoding="utf-8", timeout=30,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout or result.stderr)


if __name__ == "__main__":
    unittest.main()
