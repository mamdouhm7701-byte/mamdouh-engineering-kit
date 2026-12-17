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
            self.assertTrue((first / "docs" / "kit-memory" / "BUSINESS_RULES.md").is_file())
            (first / "docs" / "kit-memory" / "BUSINESS_RULES.md").write_text("erp only\n", encoding="utf-8")
            second_rules = (second / "docs" / "kit-memory" / "BUSINESS_RULES.md").read_text(encoding="utf-8")
            self.assertNotIn("erp only", second_rules)
            self.assertTrue((second / "AGENTS.md").is_file())

    def test_init_reuses_existing_business_docs(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp) / "app"
            docs = repo / "docs" / "project-context"
            docs.mkdir(parents=True)
            (repo / "HANDOFF.md").write_text("last task: invoice\n", encoding="utf-8")
            (docs / "business-domains.md").write_text("invoice total\n", encoding="utf-8")
            (docs / "projects.md").write_text("map\n", encoding="utf-8")
            result = run_kit("init-project", str(repo))
            self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
            self.assertIn("REUSE", result.stdout)
            self.assertFalse((repo / "docs" / "kit-memory" / "HANDOFF.md").exists())
            self.assertFalse((repo / "docs" / "kit-memory" / "BUSINESS_RULES.md").exists())
            self.assertFalse((repo / "docs" / "kit-memory" / "PROJECT_MAP.md").exists())
            self.assertEqual((repo / "HANDOFF.md").read_text(encoding="utf-8"), "last task: invoice\n")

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

    def test_install_refuses_original_kit_and_restores_after_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp) / "cursor"
            original = home / "plugins" / "local" / "mohamed-senior-engineering-kit"
            original.mkdir(parents=True)
            (original / "keep.txt").write_text("original\n", encoding="utf-8")
            refused = run_kit("install", "--cursor-home", str(home), "--no-cursor-search")
            self.assertNotEqual(refused.returncode, 0)
            self.assertIn("already installed", refused.stderr)
            self.assertEqual((original / "keep.txt").read_text(encoding="utf-8"), "original\n")
            self.assertFalse((home / "plugins" / "local" / "mamdouh-engineering-kit").exists())

        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp) / "cursor"
            home.mkdir()
            first = run_kit("install", "--cursor-home", str(home), "--no-cursor-search")
            self.assertEqual(first.returncode, 0, first.stderr or first.stdout)
            version = home / "plugins" / "local" / "mamdouh-engineering-kit" / "VERSION"
            version.write_text("previous\n", encoding="utf-8")
            spec = __import__("importlib.util").util.spec_from_file_location("kit", KIT)
            module = __import__("importlib.util").util.module_from_spec(spec)
            assert spec.loader is not None
            spec.loader.exec_module(module)

            def boom(*_args, **_kwargs):
                raise RuntimeError("simulated install failure")

            module.write_tree = boom
            with self.assertRaises(RuntimeError):
                module.install_user(False, home, False, [], False)
            self.assertEqual(version.read_text(encoding="utf-8"), "previous\n")

    def test_codex_uninstall_and_rollback_leave_foreign_config(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            codex = Path(temp) / "codex"
            agents = Path(temp) / "agents-home"
            codex.mkdir()
            (codex / "config.toml").write_text("model = \"keep\"\n", encoding="utf-8")
            installed = run_kit("install-codex", "--codex-home", str(codex), "--agents-home", str(agents))
            self.assertEqual(installed.returncode, 0, installed.stderr or installed.stdout)
            skill = agents / "skills" / "mamdouh-engineering-kit" / "global" / "project-memory" / "SKILL.md"
            skill.write_text(skill.read_text(encoding="utf-8") + "\nprevious\n", encoding="utf-8")
            updated = run_kit("install-codex", "--codex-home", str(codex), "--agents-home", str(agents))
            self.assertEqual(updated.returncode, 0, updated.stderr or updated.stdout)
            rolled = run_kit("rollback-codex", "--codex-home", str(codex), "--agents-home", str(agents))
            self.assertEqual(rolled.returncode, 0, rolled.stderr or rolled.stdout)
            self.assertIn("previous", skill.read_text(encoding="utf-8"))
            removed = run_kit("uninstall-codex", "--codex-home", str(codex), "--agents-home", str(agents))
            self.assertEqual(removed.returncode, 0, removed.stderr or removed.stdout)
            self.assertFalse((agents / "skills" / "mamdouh-engineering-kit").exists())
            self.assertFalse((codex / "AGENTS.md").exists())
            self.assertEqual((codex / "config.toml").read_text(encoding="utf-8"), "model = \"keep\"\n")

    def test_project_install_restores_after_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp) / "app"
            repo.mkdir()
            first = run_kit("install-project", "--profile", "core", str(repo))
            self.assertEqual(first.returncode, 0, first.stderr or first.stdout)
            rule = repo / ".cursor" / "rules" / "core-session.mdc"
            rule.write_text(rule.read_text(encoding="utf-8") + "\nprevious\n", encoding="utf-8")
            foreign = repo / ".cursor" / "rules" / "mine.mdc"
            foreign.write_text("keep me\n", encoding="utf-8")
            spec = __import__("importlib.util").util.spec_from_file_location("kit", KIT)
            module = __import__("importlib.util").util.module_from_spec(spec)
            assert spec.loader is not None
            spec.loader.exec_module(module)

            def boom(*_args, **_kwargs):
                raise RuntimeError("simulated project install failure")

            module.install_files = boom
            with self.assertRaises(RuntimeError):
                module.install_project("core", repo)
            self.assertIn("previous", rule.read_text(encoding="utf-8"))
            self.assertEqual(foreign.read_text(encoding="utf-8"), "keep me\n")

    def test_codex_failure_does_not_delete_user_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            codex = Path(temp) / "codex"
            agents = Path(temp) / "agents-home"
            foreign_skills = agents / "skills" / "mamdouh-engineering-kit"
            foreign_skills.mkdir(parents=True)
            user_skill = foreign_skills / "notes.txt"
            user_skill.write_text("user skill\n", encoding="utf-8")
            codex.mkdir()
            agents_file = codex / "AGENTS.md"
            agents_file.write_text("Mamdouh Engineering Kit notes from the user\n", encoding="utf-8")
            (codex / "config.toml").write_text("model = \"keep\"\n", encoding="utf-8")
            refused = run_kit("install-codex", "--codex-home", str(codex), "--agents-home", str(agents))
            self.assertNotEqual(refused.returncode, 0)
            self.assertEqual(user_skill.read_text(encoding="utf-8"), "user skill\n")
            self.assertEqual(agents_file.read_text(encoding="utf-8"), "Mamdouh Engineering Kit notes from the user\n")
            self.assertEqual((codex / "config.toml").read_text(encoding="utf-8"), "model = \"keep\"\n")

        with tempfile.TemporaryDirectory() as temp:
            codex = Path(temp) / "codex"
            agents = Path(temp) / "agents-home"
            codex.mkdir()
            agents_file = codex / "AGENTS.md"
            agents_file.write_text("user codex rules\n", encoding="utf-8")
            (codex / "config.toml").write_text("model = \"keep\"\n", encoding="utf-8")
            installed = run_kit("install-codex", "--codex-home", str(codex), "--agents-home", str(agents))
            self.assertEqual(installed.returncode, 0, installed.stderr or installed.stdout)
            skill = agents / "skills" / "mamdouh-engineering-kit" / "global" / "project-memory" / "SKILL.md"
            skill.write_text(skill.read_text(encoding="utf-8") + "\nprevious\n", encoding="utf-8")
            spec = __import__("importlib.util").util.spec_from_file_location("kit", KIT)
            module = __import__("importlib.util").util.module_from_spec(spec)
            assert spec.loader is not None
            spec.loader.exec_module(module)

            real_copytree = module.shutil.copytree
            failed = {"done": False}

            def boom(src, dst, *args, **kwargs):
                if Path(dst) == agents / "skills" / "mamdouh-engineering-kit" and not failed["done"]:
                    failed["done"] = True
                    raise RuntimeError("simulated codex install failure")
                return real_copytree(src, dst, *args, **kwargs)

            module.shutil.copytree = boom
            with self.assertRaises(RuntimeError):
                module.install_codex(codex, agents, False)
            self.assertIn("previous", skill.read_text(encoding="utf-8"))
            self.assertEqual(agents_file.read_text(encoding="utf-8"), "user codex rules\n")
            self.assertEqual((codex / "config.toml").read_text(encoding="utf-8"), "model = \"keep\"\n")

    def test_install_scripts_do_not_install_dependencies(self) -> None:
        for relative in ("installer/install.sh", "installer/install.ps1", "installer/resolve-python.ps1"):
            text = (ROOT / relative).read_text(encoding="utf-8")
            self.assertNotIn("winget", text)
            self.assertNotIn("pip install", text)
            self.assertNotIn("npm install", text)


if __name__ == "__main__":
    unittest.main()
