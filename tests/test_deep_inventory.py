#!/usr/bin/env python3
"""Deep Project Intelligence inventory tests. Standard library only."""

from __future__ import annotations

import functools
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / "skills" / "global" / "deep-project-intelligence" / "inventory.py"
FIXTURES = ROOT / "tests" / "fixtures"
PYTHON = sys.executable


def snapshot(repo: Path) -> dict[str, str]:
    hashes: dict[str, str] = {}
    for path in repo.rglob("*"):
        if path.is_symlink() or not path.is_file():
            continue
        rel = path.relative_to(repo).as_posix()
        if rel.startswith(("docs/deep-analysis/", "docs/unified/", "docs/project-context/")):
            continue
        hashes[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return hashes


def run_inventory(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [PYTHON, str(INVENTORY), str(repo), *args],
        text=True,
        capture_output=True,
        check=False,
    )


def update_registry_rows(reg_path: Path, updates: dict[str, tuple[str, str, str, str, str, str]]) -> None:
    lines: list[str] = []
    for line in reg_path.read_text().splitlines():
        matched = False
        for key, (opened, fully, symbols, deps, status, remaining) in updates.items():
            if line.startswith(f"| `{key}` |"):
                parts = [c.strip() for c in line.strip().strip("|").split("|")]
                parts[5], parts[6], parts[7], parts[8], parts[9], parts[10] = (
                    opened,
                    fully,
                    symbols,
                    deps,
                    status,
                    remaining,
                )
                lines.append("| " + " | ".join(parts) + " |")
                matched = True
                break
        if not matched:
            lines.append(line)
    reg_path.write_text("\n".join(lines) + "\n")


def real_symlinks(test):
    """Use the same test on a Linux filesystem only if Windows denies link creation."""
    @functools.wraps(test)
    def run(self):
        if os.name == "nt":
            with tempfile.TemporaryDirectory() as tmp:
                try:
                    os.symlink("missing", Path(tmp) / "probe")
                except OSError as exc:
                    if exc.winerror != 1314:
                        raise
                    if not shutil.which("wsl.exe"):
                        self.fail("Real symlinks require Windows link privileges or WSL with Python 3")
                    case = f"{type(self).__name__}.{test.__name__}"
                    print(f"Windows denied symlink creation. Running {case} in WSL", file=sys.stderr)
                    subprocess.run(
                        ["wsl.exe", "--exec", "python3", "-B", "tests/test_deep_inventory.py", "-v", case],
                        cwd=ROOT, check=True,
                    )
                    return
        return test(self)
    return run


class DeepInventoryTests(unittest.TestCase):
    def copy_fixture(self, name: str) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        repo = Path(directory.name) / "repo"
        shutil.copytree(FIXTURES / name, repo)
        return repo

    @real_symlinks
    def test_ac3_read_only_exclusions_secrets_large_sql_and_symlinks(self) -> None:
        repo = self.copy_fixture("vue-aspnet")
        (repo / "logo.png").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
        (repo / "cert.key").write_text("PRIVATE-KEY-DO-NOT-READ\n")
        (repo / "id_ed25519").write_text("SSH-KEY-DO-NOT-READ\n")
        (repo / "main.tf").write_text('resource "null_resource" "ok" {}\n')
        (repo / "helper.c").write_text("int helper(void) { return 1; }\n")
        (repo / "Sales.Tests").mkdir()
        (repo / "Sales.Tests" / "InvoiceTests.cs").write_text("public class InvoiceTests {}\n")
        (repo / "database" / "big.sql").write_text("-- large sql\n" * 45_000)
        (repo / "database" / "usp_Utf16.sql").write_bytes("CREATE PROCEDURE dbo.usp_Utf16 AS SELECT 1;\n".encode("utf-16"))
        (repo / ".aws").mkdir()
        (repo / ".aws" / "credentials").write_text("aws_secret_access_key=TOPSECRET\n")
        (repo / ".terraform").mkdir()
        (repo / ".terraform" / "provider.bin").write_bytes(b"\x00\x01\x02")
        (repo / "docs" / "specs").mkdir(parents=True)
        (repo / "docs" / "specs" / "invoice.md").write_text("# Spec\nAC-1\n")

        os.symlink(repo / ".env", repo / "config-link.json")
        os.symlink(repo / "does-not-exist", repo / "dangling.link")
        outside_file = repo.parent / "outside-target.txt"
        outside_file.write_text("OUTSIDE-DATA\n")
        os.symlink(outside_file, repo / "escape.link")

        before = snapshot(repo)
        result = run_inventory(repo)
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
        self.assertEqual(before, snapshot(repo))

        out = repo / "docs" / "deep-analysis"
        inventory_md = (out / "source-inventory.md").read_text()
        registry_md = (out / "file-analysis-registry.md").read_text()
        checkpoint = json.loads((out / ".checkpoint.json").read_text())

        all_generated = inventory_md + "\n" + registry_md + "\n" + json.dumps(checkpoint)
        for secret in ("super-secret-value", "hunter2", "change-me", "PRIVATE-KEY-DO-NOT-READ", "SSH-KEY-DO-NOT-READ", "OUTSIDE-DATA", "TOPSECRET"):
            self.assertNotIn(secret, all_generated)

        files = checkpoint["files"]
        self.assertFalse(any(".aws/" in p or ".terraform/" in p for p in files))
        for sec in (".env", "cert.key", "id_ed25519", "config-link.json"):
            self.assertEqual(files[sec]["status"], "Excluded With Reason")
            self.assertEqual(files[sec]["category"], "secret")
            self.assertEqual(files[sec]["sha256"], "NOT_READ_SECRET")

        self.assertEqual(files["logo.png"]["status"], "Excluded With Reason")
        self.assertEqual(files["dangling.link"]["status"], "Excluded With Reason")
        self.assertEqual(files["escape.link"]["status"], "Excluded With Reason")

        self.assertEqual(files["main.tf"]["status"], "Discovered")
        self.assertEqual(files["main.tf"]["category"], "config")
        self.assertEqual(files["helper.c"]["status"], "Discovered")
        self.assertEqual(files["helper.c"]["category"], "source_code")
        self.assertEqual(files["Sales.Tests/InvoiceTests.cs"]["category"], "test")
        self.assertEqual(files["database/big.sql"]["status"], "Discovered")
        self.assertEqual(files["database/big.sql"]["category"], "database")
        self.assertEqual(files["database/big.sql"]["lines"], 45_000)
        self.assertEqual(files["database/usp_Utf16.sql"]["status"], "Discovered")
        self.assertEqual(files["database/usp_Utf16.sql"]["category"], "database")
        self.assertEqual(files["database/usp_Utf16.sql"]["lines"], 1)
        self.assertEqual(files["docs/specs/invoice.md"]["category"], "documentation")

        total = checkpoint["counts"]["total"]
        by_status = checkpoint["counts"]["byStatus"]
        self.assertEqual(sum(by_status.values()), total)
        self.assertEqual(total, len(files))

    @real_symlinks
    def test_ac3_refuses_unsafe_outputs(self) -> None:
        repo = self.copy_fixture("flutter-app")
        (repo / ".git").mkdir()
        (repo / "src").mkdir()
        (repo / "src" / "source-inventory.md").write_text("user file\n")
        outside = repo.parent / "outside-deep"
        outside_link = repo / "link-out"
        os.symlink(outside, outside_link)

        for target in (str(outside), ".", ".git", "src", str(outside_link)):
            result = run_inventory(repo, "--output", target)
            self.assertNotEqual(result.returncode, 0, f"expected failure for --output {target}")
        self.assertFalse(outside.exists())
        self.assertEqual((repo / "src" / "source-inventory.md").read_text(), "user file\n")

    def test_ac4_zero_one_multiple_doc_sources_and_auto_resume(self) -> None:
        zero_repo = self.copy_fixture("flutter-app")
        res0 = run_inventory(zero_repo)
        self.assertEqual(res0.returncode, 0, res0.stderr)
        cp0 = json.loads((zero_repo / "docs" / "deep-analysis" / ".checkpoint.json").read_text())
        self.assertEqual(cp0["docSources"], [])
        self.assertIn("None detected", (zero_repo / "docs" / "deep-analysis" / "source-inventory.md").read_text())

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            app = root / "app"
            shutil.copytree(FIXTURES / "react-node", app)
            (app / "docs" / "source-a").mkdir(parents=True)
            (app / "docs" / "source-a" / "overview.md").write_text("# Overview\nA\n")
            (app / "docs" / "source-a" / "rules.md").write_text("# Rules\nR\n")
            (app / "docs" / "project-context").mkdir(parents=True)
            (app / "docs" / "project-context" / "projects.md").write_text("# Projects\n")

            ext_b = root / "external-docs-b"
            ext_b.mkdir()
            (ext_b / "architecture.md").write_text("# External B\nB\n")
            (ext_b / "Helper.cs").write_text("public class Helper {}\n")

            dup = run_inventory(app, "--doc-source", "Same=docs/source-a", "--doc-source", f"Same={ext_b}")
            self.assertNotEqual(dup.returncode, 0)
            self.assertIn("Duplicate", dup.stderr)

            res1 = run_inventory(app, "--doc-source", "SourceA=docs/source-a")
            self.assertEqual(res1.returncode, 0, res1.stderr)
            cp1 = json.loads((app / "docs" / "deep-analysis" / ".checkpoint.json").read_text())
            self.assertEqual(cp1["docSources"][0]["label"], "SourceA")
            self.assertEqual(cp1["docSources"][0]["count"], 2)

            res2 = run_inventory(
                app,
                "--doc-source",
                "SourceA=docs/source-a",
                "--doc-source",
                f"SourceB={ext_b}",
                "--doc-source",
                "Context=docs/project-context",
            )
            self.assertEqual(res2.returncode, 0, res2.stderr)
            cp2 = json.loads((app / "docs" / "deep-analysis" / ".checkpoint.json").read_text())
            labels = {d["label"]: d["count"] for d in cp2["docSources"]}
            self.assertEqual(labels, {"SourceA": 2, "SourceB": 2, "Context": 1})
            self.assertEqual(cp2["files"]["doc-source:SourceB/Helper.cs"]["category"], "source_code")
            self.assertEqual(cp2["files"]["doc-source:SourceB/architecture.md"]["category"], "documentation")

            # Mark an external doc file Fully Analyzed, then re-run without repeating --doc-source
            reg = app / "docs" / "deep-analysis" / "file-analysis-registry.md"
            update_registry_rows(
                reg,
                {"doc-source:SourceB/architecture.md": ("Yes", "Yes", "arch", "none", "Fully Analyzed", "none")},
            )
            res_resume = run_inventory(app)
            self.assertEqual(res_resume.returncode, 0, res_resume.stderr)
            cp3 = json.loads((app / "docs" / "deep-analysis" / ".checkpoint.json").read_text())
            self.assertEqual(cp3["files"]["doc-source:SourceB/architecture.md"]["status"], "Fully Analyzed")
            self.assertEqual({d["label"] for d in cp3["docSources"]}, {"SourceA", "SourceB", "Context"})

    def test_ac4_include_siblings_one_parent_level_and_resume(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            grandparent = Path(tmp)
            uncle = grandparent / "uncle-api"
            uncle.mkdir()
            (uncle / "package.json").write_text('{"name":"uncle"}\n')
            (uncle / "index.js").write_text("console.log('uncle');\n")

            workspace = grandparent / "workspace"
            workspace.mkdir()
            app_a = workspace / "app-a"
            shutil.copytree(FIXTURES / "flutter-app", app_a)

            app_b = workspace / "app-b"
            (app_b / ".github" / "workflows").mkdir(parents=True)
            (app_b / ".github" / "workflows" / "ci.yml").write_text("name: CI\n")
            (app_b / ".cursor" / "rules").mkdir(parents=True)
            (app_b / ".cursor" / "rules" / "local.mdc").write_text("---\ndescription: x\n---\n")
            (app_b / "go.mod").write_text("module example.com/appb\n")
            (app_b / "main.go").write_text("package main\nfunc main() {}\n")

            hidden = workspace / ".hidden-sibling"
            hidden.mkdir()
            (hidden / "package.json").write_text('{"name":"hidden"}\n')

            res = run_inventory(app_a, "--include-siblings")
            self.assertEqual(res.returncode, 0, res.stderr)
            cp = json.loads((app_a / "docs" / "deep-analysis" / ".checkpoint.json").read_text())
            self.assertEqual(cp["siblings"], ["app-b"])
            self.assertEqual(cp["files"]["../app-b/.github/workflows/ci.yml"]["category"], "build_deploy")
            self.assertEqual(cp["files"]["../app-b/.cursor/rules/local.mdc"]["category"], "cursor_config")
            self.assertFalse(any("uncle" in path for path in cp["files"]))
            self.assertFalse(any(".hidden-sibling" in path for path in cp["files"]))

            reg = app_a / "docs" / "deep-analysis" / "file-analysis-registry.md"
            update_registry_rows(reg, {"../app-b/main.go": ("Yes", "Yes", "main", "none", "Fully Analyzed", "none")})
            res_again = run_inventory(app_a)
            self.assertEqual(res_again.returncode, 0, res_again.stderr)
            cp2 = json.loads((app_a / "docs" / "deep-analysis" / ".checkpoint.json").read_text())
            self.assertEqual(cp2["files"]["../app-b/main.go"]["status"], "Fully Analyzed")
            self.assertTrue(cp2["includeSiblings"])

    def test_ac4_incremental_statuses_removals_and_manual_preservation(self) -> None:
        repo = self.copy_fixture("react-node")
        first = run_inventory(repo, "--batch-size", "2")
        self.assertEqual(first.returncode, 0, first.stderr)

        reg_path = repo / "docs" / "deep-analysis" / "file-analysis-registry.md"
        update_registry_rows(
            reg_path,
            {
                "package.json": ("Yes", "Yes", "scripts, deps", "react, express", "Fully Analyzed", "none"),
                "src/index.js": ("Yes", "No", "render", "App", "Opened", "trace App"),
                "server/index.js": ("Yes", "No", "GET /api/tasks", "express", "Partially Analyzed", "check middleware"),
                "src/App.jsx": ("Yes", "Yes", "App", "react", "Fully Analyzed", "none"),
            },
        )

        (repo / "src" / "App.jsx").write_text("export default function App() { return <div>changed</div>; }\n")
        (repo / "src" / "Extra.jsx").write_text("export function Extra() { return null; }\n")
        old_css = repo / "src" / "gone.css"
        old_css.write_text("body {}\n")
        old_css.unlink()

        # Add a file, scan it, then delete it to test removal accounting
        temp_file = repo / "src" / "TempNote.txt"
        temp_file.write_text("temp\n")
        run_inventory(repo, "--batch-size", "2")
        temp_file.unlink()

        second = run_inventory(repo, "--batch-size", "2")
        self.assertEqual(second.returncode, 0, second.stderr)
        cp2 = json.loads((repo / "docs" / "deep-analysis" / ".checkpoint.json").read_text())
        self.assertEqual(cp2["files"]["package.json"]["status"], "Fully Analyzed")
        self.assertEqual(cp2["files"]["src/index.js"]["status"], "Opened")
        self.assertEqual(cp2["files"]["server/index.js"]["status"], "Partially Analyzed")
        self.assertEqual(cp2["files"]["src/App.jsx"]["status"], "Requires Further Investigation")
        self.assertEqual(cp2["files"]["src/Extra.jsx"]["status"], "Discovered")
        self.assertEqual(cp2["files"]["src/TempNote.txt"]["status"], "Excluded With Reason")
        self.assertIn("removed from disk", cp2["files"]["src/TempNote.txt"]["remaining_work"])

        # Manual marker on source-inventory.md AND file-analysis-registry.md survives even --refresh
        inv_path = repo / "docs" / "deep-analysis" / "source-inventory.md"
        inv_path.write_text("<!-- deep-analysis:manual -->\n# Custom Inventory\nKEEP-THIS\n")
        reg_path.write_text("<!-- deep-analysis:manual -->\n" + reg_path.read_text())
        refreshed = run_inventory(repo, "--refresh")
        self.assertEqual(refreshed.returncode, 0, refreshed.stderr)
        self.assertIn("KEEP-THIS", inv_path.read_text())
        cp3 = json.loads((repo / "docs" / "deep-analysis" / ".checkpoint.json").read_text())
        # The registry stores no content hash, so a status it carries forward cannot be proven unchanged.
        # Fail safe: it becomes Requires Further Investigation instead of Fully Analyzed.
        self.assertEqual(cp3["files"]["package.json"]["status"], "Requires Further Investigation")

    def test_ac4_resume_across_runs_and_large_repository(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "large-repo"
            (repo / "src" / "modules").mkdir(parents=True)
            (repo / "frontend" / "pages").mkdir(parents=True)
            (repo / "database" / "procs").mkdir(parents=True)
            (repo / "node_modules" / "pkg").mkdir(parents=True)
            (repo / "node_modules" / "pkg" / "index.js").write_text("ignored\n")

            for i in range(120):
                (repo / "src" / "modules" / f"svc_{i:03d}.cs").write_text(f"public class Svc{i} {{}}\n")
                (repo / "frontend" / "pages" / f"page_{i:03d}.vue").write_text(f"<template>{i}</template>\n")
            for i in range(80):
                (repo / "database" / "procs" / f"usp_{i:03d}.sql").write_text(f"CREATE PROCEDURE usp_{i} AS SELECT {i};\n")

            res1 = run_inventory(repo, "--batch-size", "25")
            self.assertEqual(res1.returncode, 0, res1.stderr)
            out = repo / "docs" / "deep-analysis"
            cp1 = json.loads((out / ".checkpoint.json").read_text())
            self.assertEqual(cp1["counts"]["total"], 320)
            self.assertEqual(cp1["counts"]["pending"], 320)
            self.assertFalse(any("node_modules" in p for p in cp1["files"]))

            inv_text = (out / "source-inventory.md").read_text()
            next_batch_section = inv_text.split("## Next Batch to Analyze", 1)[1]
            batch_items = [line for line in next_batch_section.splitlines() if line.startswith("- `")]
            self.assertEqual(len(batch_items), 25)

            # Complete first 25 files, then simulate interruption and resume
            reg_path = out / "file-analysis-registry.md"
            first_25 = sorted(cp1["files"].keys())[:25]
            updates = {p: ("Yes", "Yes", "sym", "none", "Fully Analyzed", "none") for p in first_25}
            update_registry_rows(reg_path, updates)

            res2 = run_inventory(repo, "--batch-size", "25")
            self.assertEqual(res2.returncode, 0, res2.stderr)
            cp2 = json.loads((out / ".checkpoint.json").read_text())
            self.assertEqual(cp2["counts"]["pending"], 295)
            self.assertEqual(cp2["counts"]["byStatus"]["Fully Analyzed"], 25)
            inv2_next = (out / "source-inventory.md").read_text().split("## Next Batch to Analyze", 1)[1]
            for done_path in first_25:
                self.assertNotIn(f"- `{done_path}`", inv2_next)

    def test_ac4_corrupted_checkpoint_fails_closed_and_refresh_resets(self) -> None:
        repo = self.copy_fixture("react-node")
        first = run_inventory(repo)
        self.assertEqual(first.returncode, 0, first.stderr)
        out = repo / "docs" / "deep-analysis"
        reg_path = out / "file-analysis-registry.md"
        update_registry_rows(
            reg_path,
            {"package.json": ("Yes", "Yes", "scripts", "none", "Fully Analyzed", "none")},
        )
        (repo / "package.json").write_text('{"name": "changed-after-analysis"}\n')
        cp_path = out / ".checkpoint.json"

        # Truncated JSON: must refuse, must not carry Fully Analyzed forward
        cp_path.write_text("{corrupt-truncated-json")
        refused = run_inventory(repo)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("corrupted", refused.stderr)
        self.assertIn("--refresh", refused.stderr)
        self.assertEqual(cp_path.read_text(), "{corrupt-truncated-json")

        # Non-UTF-8 corruption: same fail-closed behavior, no traceback
        cp_path.write_bytes(b'{"x": \xff\xfe garbage')
        refused_bytes = run_inventory(repo)
        self.assertNotEqual(refused_bytes.returncode, 0)
        self.assertNotIn("Traceback", refused_bytes.stderr)
        self.assertIn("--refresh", refused_bytes.stderr)

        # --refresh rebuilds: the changed file is Discovered, not Fully Analyzed
        rebuilt = run_inventory(repo, "--refresh")
        self.assertEqual(rebuilt.returncode, 0, rebuilt.stderr)
        self.assertIn("corrupted checkpoint", rebuilt.stderr)
        cp = json.loads(cp_path.read_text())
        self.assertEqual(cp["files"]["package.json"]["status"], "Discovered")

        # Valid JSON from another tool is refused without --refresh
        foreign_dir = repo / "custom-data"
        foreign_dir.mkdir()
        (foreign_dir / ".checkpoint.json").write_text('{"other": 1}\n')
        refused_foreign = run_inventory(repo, "--output", "custom-data")
        self.assertNotEqual(refused_foreign.returncode, 0)
        self.assertIn("Refusing to overwrite", refused_foreign.stderr)

    def test_ac3_saved_doc_source_outside_allowed_roots_is_not_read(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            workspace = base / "workspace"
            repo = workspace / "app"
            shutil.copytree(FIXTURES / "flutter-app", repo)
            private = base / "private"
            private.mkdir()
            (private / "notes.txt").write_text("PRIVATE-NOTES\n")
            self.assertEqual(run_inventory(repo).returncode, 0)
            cp_path = repo / "docs" / "deep-analysis" / ".checkpoint.json"
            cp = json.loads(cp_path.read_text())
            cp["docSources"] = [{"label": "Crafted", "path": str(private), "origin": "external", "count": 0}]
            cp_path.write_text(json.dumps(cp))
            res = run_inventory(repo)
            self.assertEqual(res.returncode, 0, res.stderr)
            after = json.loads(cp_path.read_text())
            self.assertEqual(after["docSources"], [])
            self.assertNotIn("PRIVATE-NOTES", (repo / "docs" / "deep-analysis" / "source-inventory.md").read_text())

    @real_symlinks
    def test_ac3_symlink_into_git_and_secret_named_root_file(self) -> None:
        repo = self.copy_fixture("react-node")
        (repo / ".git").mkdir()
        (repo / ".git" / "config").write_text("[remote]\nurl = https://user:TOKEN@host\n")
        os.symlink(repo / ".git" / "config", repo / "git-config-link.txt")
        (repo / "credentials").write_text("password=HIDDEN-VALUE\n")
        res = run_inventory(repo)
        self.assertEqual(res.returncode, 0, res.stderr)
        cp = json.loads((repo / "docs" / "deep-analysis" / ".checkpoint.json").read_text())
        self.assertNotIn("git-config-link.txt", {k for k, v in cp["files"].items() if v["status"] == "Discovered"})
        self.assertEqual(cp["files"]["git-config-link.txt"]["status"], "Excluded With Reason")
        self.assertEqual(cp["files"]["credentials"]["sha256"], "NOT_READ_SECRET")
        all_text = (repo / "docs" / "deep-analysis" / "file-analysis-registry.md").read_text() + json.dumps(cp)
        self.assertNotIn("TOKEN", all_text)
        self.assertNotIn("HIDDEN-VALUE", all_text)

    def test_ac4_atomic_write_leaves_no_temp_files_on_failure(self) -> None:
        import importlib.util
        from unittest import mock

        spec = importlib.util.spec_from_file_location("inventory_under_test", INVENTORY)
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "registry.md"
            target.write_text("old\n")
            with mock.patch.object(module.os, "replace", side_effect=OSError("simulated failure")):
                with self.assertRaises(OSError):
                    module.write_atomic(target, "new\n")
            self.assertEqual(target.read_text(), "old\n")
            self.assertEqual([p.name for p in Path(tmp).iterdir() if p.name.endswith(".tmp")], [])

    def test_ac4_missing_hash_counts_as_changed(self) -> None:
        repo = self.copy_fixture("react-node")
        self.assertEqual(run_inventory(repo).returncode, 0)
        out = repo / "docs" / "deep-analysis"
        update_registry_rows(
            out / "file-analysis-registry.md",
            {"package.json": ("Yes", "Yes", "scripts", "none", "Fully Analyzed", "none")},
        )
        cp_path = out / ".checkpoint.json"
        cp = json.loads(cp_path.read_text())
        cp["files"]["package.json"].pop("sha256", None)
        cp["files"]["package.json"].pop("seen_sha256", None)
        cp_path.write_text(json.dumps(cp))
        res = run_inventory(repo)
        self.assertEqual(res.returncode, 0, res.stderr)
        after = json.loads(cp_path.read_text())
        self.assertEqual(after["files"]["package.json"]["status"], "Requires Further Investigation")

    def test_ac4_manual_registry_drift_is_not_hidden_on_next_run(self) -> None:
        repo = self.copy_fixture("react-node")
        self.assertEqual(run_inventory(repo).returncode, 0)
        out = repo / "docs" / "deep-analysis"
        reg_path = out / "file-analysis-registry.md"
        original = (repo / "package.json").read_bytes()
        reg_path.write_text("<!-- deep-analysis:manual -->\n" + reg_path.read_text())
        update_registry_rows(
            reg_path,
            {"package.json": ("Yes", "Yes", "scripts", "none", "Fully Analyzed", "none")},
        )
        self.assertEqual(run_inventory(repo).returncode, 0)  # acknowledges the analyzed hash
        (repo / "package.json").write_text('{"name": "changed"}\n')
        self.assertEqual(run_inventory(repo).returncode, 0)  # drift detected
        cp_path = out / ".checkpoint.json"
        self.assertEqual(json.loads(cp_path.read_text())["files"]["package.json"]["status"], "Requires Further Investigation")
        self.assertEqual(run_inventory(repo).returncode, 0)  # second run must still show the drift
        self.assertEqual(json.loads(cp_path.read_text())["files"]["package.json"]["status"], "Requires Further Investigation")
        self.assertIn("Fully Analyzed", reg_path.read_text())  # manual registry is never rewritten
        (repo / "package.json").write_bytes(original)
        self.assertEqual(run_inventory(repo).returncode, 0)  # content matches the analyzed hash again
        self.assertEqual(json.loads(cp_path.read_text())["files"]["package.json"]["status"], "Fully Analyzed")

    def test_ac4_non_manual_drift_then_reanalysis_is_accepted(self) -> None:
        repo = self.copy_fixture("react-node")
        self.assertEqual(run_inventory(repo).returncode, 0)
        out = repo / "docs" / "deep-analysis"
        reg_path = out / "file-analysis-registry.md"
        update_registry_rows(
            reg_path,
            {"package.json": ("Yes", "Yes", "scripts", "none", "Fully Analyzed", "none")},
        )
        self.assertEqual(run_inventory(repo).returncode, 0)
        (repo / "package.json").write_text('{"name": "changed"}\n')
        self.assertEqual(run_inventory(repo).returncode, 0)
        cp_path = out / ".checkpoint.json"
        self.assertEqual(json.loads(cp_path.read_text())["files"]["package.json"]["status"], "Requires Further Investigation")
        self.assertEqual(run_inventory(repo).returncode, 0)
        self.assertEqual(json.loads(cp_path.read_text())["files"]["package.json"]["status"], "Requires Further Investigation")
        # Agent re-analyzes the current content and records Fully Analyzed in the registry
        update_registry_rows(
            reg_path,
            {"package.json": ("Yes", "Yes", "name", "none", "Fully Analyzed", "none")},
        )
        self.assertEqual(run_inventory(repo).returncode, 0)
        self.assertEqual(json.loads(cp_path.read_text())["files"]["package.json"]["status"], "Fully Analyzed")

    def test_ac4_file_that_became_binary_is_excluded_not_fully_analyzed(self) -> None:
        repo = self.copy_fixture("react-node")
        self.assertEqual(run_inventory(repo).returncode, 0)
        out = repo / "docs" / "deep-analysis"
        update_registry_rows(
            out / "file-analysis-registry.md",
            {"package.json": ("Yes", "Yes", "scripts", "none", "Fully Analyzed", "none")},
        )
        (repo / "package.json").write_bytes(b"\x00\x01binary\x00")
        self.assertEqual(run_inventory(repo).returncode, 0)
        cp = json.loads((out / ".checkpoint.json").read_text())
        self.assertEqual(cp["files"]["package.json"]["status"], "Excluded With Reason")

    def test_ac4_checkpoint_without_file_list_is_corrupt_and_refresh_only(self) -> None:
        repo = self.copy_fixture("react-node")
        self.assertEqual(run_inventory(repo).returncode, 0)
        out = repo / "docs" / "deep-analysis"
        cp_path = out / ".checkpoint.json"
        cp = json.loads(cp_path.read_text())
        cp.pop("files")
        cp_path.write_text(json.dumps(cp))
        refused = run_inventory(repo)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("--refresh", refused.stderr)
        self.assertEqual(json.loads(cp_path.read_text()), cp)
        self.assertEqual(run_inventory(repo, "--refresh").returncode, 0)

    def test_ac4_refresh_never_overwrites_foreign_checkpoint(self) -> None:
        repo = self.copy_fixture("react-node")
        self.assertEqual(run_inventory(repo).returncode, 0)
        cp_path = repo / "docs" / "deep-analysis" / ".checkpoint.json"
        cp_path.write_text('{"other": "tool"}\n')
        res = run_inventory(repo, "--refresh")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("Refusing to overwrite", res.stderr)
        self.assertEqual(cp_path.read_text(), '{"other": "tool"}\n')

    def test_ac3_saved_doc_sources_reject_hidden_and_parent_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "app"
            shutil.copytree(FIXTURES / "flutter-app", repo)
            (repo / ".git").mkdir(exist_ok=True)
            (repo / ".git" / "config").write_text("[remote]\nurl = TOKEN-IN-GIT\n")
            (base / ".zsh_history").write_text("SECRET-HISTORY\n")
            (base / "sibling").mkdir()
            (base / "sibling" / "notes.md").write_text("# sibling notes\n")
            self.assertEqual(run_inventory(repo).returncode, 0)
            cp_path = repo / "docs" / "deep-analysis" / ".checkpoint.json"
            cp = json.loads(cp_path.read_text())
            cp["docSources"] = [
                {"label": "A", "path": str(repo / ".git" / "config"), "origin": "in-repo", "count": 0},
                {"label": "B", "path": str(base), "origin": "external", "count": 0},
                {"label": "C", "path": str(base / ".zsh_history"), "origin": "external", "count": 0},
                {"label": "D", "path": str(base / "sibling"), "origin": "external", "count": 0},
            ]
            cp_path.write_text(json.dumps(cp))
            res = run_inventory(repo)
            self.assertEqual(res.returncode, 0, res.stderr)
            after = json.loads(cp_path.read_text())
            self.assertEqual([d["label"] for d in after["docSources"]], ["D"])
            text = (repo / "docs" / "deep-analysis" / "source-inventory.md").read_text()
            self.assertNotIn("TOKEN-IN-GIT", text)
            self.assertNotIn("SECRET-HISTORY", text)

    @real_symlinks
    def test_ac3_symlink_into_output_folder_is_not_listed(self) -> None:
        repo = self.copy_fixture("react-node")
        self.assertEqual(run_inventory(repo).returncode, 0)
        os.symlink(repo / "docs" / "deep-analysis" / ".checkpoint.json", repo / "cp-link.json")
        res = run_inventory(repo)
        self.assertEqual(res.returncode, 0, res.stderr)
        cp = json.loads((repo / "docs" / "deep-analysis" / ".checkpoint.json").read_text())
        self.assertEqual(cp["files"]["cp-link.json"]["status"], "Excluded With Reason")

    def test_ac4_manual_requires_investigation_row_acknowledges_current_content(self) -> None:
        repo = self.copy_fixture("react-node")
        self.assertEqual(run_inventory(repo).returncode, 0)
        out = repo / "docs" / "deep-analysis"
        reg_path = out / "file-analysis-registry.md"
        cp_path = out / ".checkpoint.json"
        reg_path.write_text("<!-- deep-analysis:manual -->\n" + reg_path.read_text())
        update_registry_rows(reg_path, {"package.json": ("Yes", "Yes", "scripts", "none", "Fully Analyzed", "none")})
        self.assertEqual(run_inventory(repo).returncode, 0)
        (repo / "package.json").write_text('{"name": "v2"}\n')
        self.assertEqual(run_inventory(repo).returncode, 0)
        self.assertEqual(json.loads(cp_path.read_text())["files"]["package.json"]["status"], "Requires Further Investigation")
        # Owner resets the row to Requires Further Investigation, the tool acknowledges v2, then the owner analyzes v2
        update_registry_rows(reg_path, {"package.json": ("Yes", "No", "-", "-", "Requires Further Investigation", "investigating v2")})
        self.assertEqual(run_inventory(repo).returncode, 0)
        update_registry_rows(reg_path, {"package.json": ("Yes", "Yes", "name", "none", "Fully Analyzed", "none")})
        self.assertEqual(run_inventory(repo).returncode, 0)
        self.assertEqual(json.loads(cp_path.read_text())["files"]["package.json"]["status"], "Fully Analyzed")

    def test_ac4_agent_exclusion_survives_unchanged_reruns(self) -> None:
        repo = self.copy_fixture("react-node")
        (repo / "generated.txt").write_text("generated\n")
        self.assertEqual(run_inventory(repo).returncode, 0)
        out = repo / "docs" / "deep-analysis"
        reg_path = out / "file-analysis-registry.md"
        cp_path = out / ".checkpoint.json"
        update_registry_rows(reg_path, {"generated.txt": ("No", "Excluded", "-", "-", "Excluded With Reason", "generated file, out of scope")})
        for _ in range(2):
            self.assertEqual(run_inventory(repo).returncode, 0)
            cp = json.loads(cp_path.read_text())
            self.assertEqual(cp["files"]["generated.txt"]["status"], "Excluded With Reason")
            self.assertEqual(cp["files"]["generated.txt"]["remaining_work"], "generated file, out of scope")
        (repo / "generated.txt").write_text("changed generated\n")
        self.assertEqual(run_inventory(repo).returncode, 0)
        self.assertEqual(json.loads(cp_path.read_text())["files"]["generated.txt"]["status"], "Discovered")

    def test_ac4_removed_then_restored_file_is_discovered_not_excluded(self) -> None:
        repo = self.copy_fixture("react-node")
        (repo / "temp.txt").write_text("same bytes\n")
        self.assertEqual(run_inventory(repo).returncode, 0)
        out = repo / "docs" / "deep-analysis"
        cp_path = out / ".checkpoint.json"
        (repo / "temp.txt").unlink()
        self.assertEqual(run_inventory(repo).returncode, 0)
        self.assertEqual(json.loads(cp_path.read_text())["files"]["temp.txt"]["status"], "Excluded With Reason")
        (repo / "temp.txt").write_text("same bytes\n")
        self.assertEqual(run_inventory(repo).returncode, 0)
        self.assertEqual(json.loads(cp_path.read_text())["files"]["temp.txt"]["status"], "Discovered")

    def test_ac3_output_path_that_is_a_file_is_refused_cleanly(self) -> None:
        repo = self.copy_fixture("react-node")
        res = run_inventory(repo, "--output", "package.json")
        self.assertNotEqual(res.returncode, 0)
        self.assertNotIn("Traceback", res.stderr)
        self.assertIn("non-directory", res.stderr)
        self.assertIn('"name"', (repo / "package.json").read_text())

    def test_ac4_opened_row_counts_as_pending_for_unified_gate(self) -> None:
        repo = self.copy_fixture("react-node")
        self.assertEqual(run_inventory(repo).returncode, 0)
        out = repo / "docs" / "deep-analysis"
        reg_path = out / "file-analysis-registry.md"
        cp_path = out / ".checkpoint.json"
        update_registry_rows(reg_path, {"package.json": ("Yes", "No", "scripts", "none", "Opened", "finish")})
        self.assertEqual(run_inventory(repo).returncode, 0)
        opened_pending = json.loads(cp_path.read_text())["counts"]["pending"]
        self.assertEqual(json.loads(cp_path.read_text())["files"]["package.json"]["status"], "Opened")
        update_registry_rows(reg_path, {"package.json": ("Yes", "Yes", "scripts", "none", "Fully Analyzed", "none")})
        self.assertEqual(run_inventory(repo).returncode, 0)
        fully_pending = json.loads(cp_path.read_text())["counts"]["pending"]
        self.assertEqual(opened_pending - fully_pending, 1)

    def test_ac3_non_file_at_output_name_is_refused_before_writing(self) -> None:
        repo = self.copy_fixture("react-node")
        out = repo / "docs" / "deep-analysis"
        (out / "file-analysis-registry.md").mkdir(parents=True)
        res = run_inventory(repo)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("non-file", res.stderr)
        self.assertFalse((out / "source-inventory.md").exists())

    def test_ac4_excluded_row_restored_as_text_is_discovered_not_requires_investigation(self) -> None:
        repo = self.copy_fixture("react-node")
        (repo / "notes.txt").write_text("first\n")
        self.assertEqual(run_inventory(repo).returncode, 0)
        out = repo / "docs" / "deep-analysis"
        cp_path = out / ".checkpoint.json"
        (repo / "notes.txt").write_bytes(b"\x00bin\x00")
        self.assertEqual(run_inventory(repo).returncode, 0)
        self.assertEqual(json.loads(cp_path.read_text())["files"]["notes.txt"]["status"], "Excluded With Reason")
        (repo / "notes.txt").write_text("new text\n")
        self.assertEqual(run_inventory(repo).returncode, 0)
        self.assertEqual(json.loads(cp_path.read_text())["files"]["notes.txt"]["status"], "Discovered")

    def test_ac3_root_parent_saved_source_does_not_crash(self) -> None:
        import importlib.util

        spec = importlib.util.spec_from_file_location("inventory_under_test2", INVENTORY)
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)
        # Repo whose parent is the filesystem root: an outside path must be refused, not raise ValueError
        self.assertFalse(module.is_allowed_saved_source(Path("/etc").resolve(), Path("/kit-test-missing-repo")))
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "app"
            (repo / "docs").mkdir(parents=True)
            self.assertTrue(module.is_allowed_saved_source((repo / "docs").resolve(), repo.resolve()))
            self.assertFalse(module.is_allowed_saved_source(repo.parent.resolve(), repo.resolve()))


if __name__ == "__main__":
    unittest.main()
