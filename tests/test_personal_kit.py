#!/usr/bin/env python3
"""Personal kit checks. Temporary directories only. Does not install onto the machine."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "scripts" / "kit.py"
PYTHON = sys.executable


def run_kit(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([PYTHON, str(KIT), *args], text=True, capture_output=True, check=False)


class PersonalKitTests(unittest.TestCase):
    def test_only_core_session_is_always_on(self) -> None:
        always = []
        for path in (ROOT / "rules").glob("*.mdc"):
            front = path.read_text(encoding="utf-8").split("---", 2)[1]
            if "alwaysApply: true" in front:
                always.append(path.name)
        self.assertEqual(always, ["core-session.mdc"])
        size = (ROOT / "rules" / "core-session.mdc").stat().st_size
        self.assertLess(size, 4500)

    def test_dry_run_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp) / "cursor"
            home.mkdir()
            result = run_kit("install", "--cursor-home", str(home), "--no-cursor-search", "--dry-run")
            self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
            self.assertIn("Dry run", result.stdout)
            self.assertFalse((home / "plugins").exists())
            self.assertFalse((home / "skills").exists())

    def test_init_project_keeps_existing_files_and_isolates_projects(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            first = Path(temp) / "erp"
            second = Path(temp) / "qa"
            first.mkdir()
            second.mkdir()
            (first / "AGENTS.md").write_text("erp business rule: invoice total\n", encoding="utf-8")
            (first / "app.txt").write_text("keep-erp\n", encoding="utf-8")
            created = run_kit("init-project", str(first))
            self.assertEqual(created.returncode, 0, created.stderr or created.stdout)
            again = run_kit("init-project", str(first))
            self.assertEqual(again.returncode, 0, again.stderr or again.stdout)
            other = run_kit("init-project", str(second))
            self.assertEqual(other.returncode, 0, other.stderr or other.stdout)
            self.assertEqual((first / "AGENTS.md").read_text(encoding="utf-8"), "erp business rule: invoice total\n")
            self.assertEqual((first / "app.txt").read_text(encoding="utf-8"), "keep-erp\n")
            (first / "docs" / "kit-memory" / "BUSINESS_RULES.md").write_text("erp only\n", encoding="utf-8")
            second_rules = (second / "docs" / "kit-memory" / "BUSINESS_RULES.md").read_text(encoding="utf-8")
            self.assertNotIn("erp only", second_rules)
            self.assertTrue((second / "AGENTS.md").is_file())

    def test_backup_rollback_and_capability_disable(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp) / "cursor"
            home.mkdir()
            first = run_kit("install", "--cursor-home", str(home), "--no-cursor-search")
            self.assertEqual(first.returncode, 0, first.stderr or first.stdout)
            marker = home / "plugins" / "local" / "mamdouh-engineering-kit" / "VERSION"
            marker.write_text("previous\n", encoding="utf-8")
            disabled = run_kit("capability", "disable", "qa-intelligence", "--cursor-home", str(home))
            self.assertEqual(disabled.returncode, 0, disabled.stderr or disabled.stdout)
            second = run_kit("install", "--cursor-home", str(home), "--no-cursor-search")
            self.assertEqual(second.returncode, 0, second.stderr or second.stdout)
            skill = home / "skills" / "mamdouh-engineering-kit" / "global" / "qa-intelligence" / "SKILL.md"
            self.assertFalse(skill.exists())
            rolled = run_kit("rollback", "--cursor-home", str(home))
            self.assertEqual(rolled.returncode, 0, rolled.stderr or rolled.stdout)
            self.assertEqual(marker.read_text(encoding="utf-8"), "previous\n")

    def test_codex_install_preserves_foreign_agents_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            codex = Path(temp) / "codex"
            agents = Path(temp) / "agents-home"
            codex.mkdir()
            (codex / "AGENTS.md").write_text("user codex rules\n", encoding="utf-8")
            (codex / "config.toml").write_text("model = \"keep\"\n", encoding="utf-8")
            dry = run_kit(
                "install-codex",
                "--codex-home",
                str(codex),
                "--agents-home",
                str(agents),
                "--dry-run",
            )
            self.assertEqual(dry.returncode, 0, dry.stderr or dry.stdout)
            self.assertFalse((agents / "skills").exists())
            installed = run_kit(
                "install-codex",
                "--codex-home",
                str(codex),
                "--agents-home",
                str(agents),
            )
            self.assertEqual(installed.returncode, 0, installed.stderr or installed.stdout)
            self.assertEqual((codex / "AGENTS.md").read_text(encoding="utf-8"), "user codex rules\n")
            self.assertEqual((codex / "config.toml").read_text(encoding="utf-8"), "model = \"keep\"\n")
            skill = agents / "skills" / "mamdouh-engineering-kit" / "global" / "project-memory" / "SKILL.md"
            self.assertTrue(skill.is_file())

    def test_measure_context_reports_bytes(self) -> None:
        result = subprocess.run(
            [PYTHON, str(ROOT / "scripts" / "measure_context.py")],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["alwaysApplyFiles"], 1)
        self.assertLess(payload["alwaysApplyBytes"], 4500)


if __name__ == "__main__":
    unittest.main()
