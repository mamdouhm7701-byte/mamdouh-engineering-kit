#!/usr/bin/env python3
"""Project Intelligence scanner tests. Standard library only."""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DISCOVER = ROOT / "skills" / "global" / "project-intelligence" / "discover.py"
FIXTURES = ROOT / "tests" / "fixtures"
PYTHON = sys.executable


def snapshot(repo: Path, suffix: str | None = None) -> dict[str, str]:
    hashes: dict[str, str] = {}
    for path in repo.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(repo).as_posix()
        if relative.startswith("docs/project-context/") and suffix is None:
            continue
        if suffix is not None and path.suffix != suffix:
            continue
        hashes[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
    return hashes


def run_discover(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [PYTHON, str(DISCOVER), str(repo), *args],
        text=True,
        capture_output=True,
        check=False,
    )


def context_text(repo: Path) -> str:
    root = repo / "docs" / "project-context"
    parts = [path.read_text(errors="replace") for path in sorted(root.rglob("*.md"))]
    return "\n".join(parts)


class DiscoverTests(unittest.TestCase):
    def copy_fixture(self, name: str) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        repo = Path(directory.name) / "repo"
        shutil.copytree(FIXTURES / name, repo)
        return repo

    def test_vue_aspnet_detection_and_read_only_boundary(self) -> None:
        repo = self.copy_fixture("vue-aspnet")
        before = snapshot(repo)
        result = run_discover(repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(before, snapshot(repo))
        text = context_text(repo)
        self.assertIn("Vue", text)
        self.assertIn("2.7.16", text)
        self.assertIn("net8.0", text)
        self.assertIn("ASP.NET Core", text)
        card = (repo / "docs" / "project-context" / "projects.md").read_text()
        self.assertIn("`frontend/` is frontend", card)
        self.assertIn("`backend/Sales.Api/` is backend", card)
        self.assertIn("frontend/package.json", card)
        self.assertIn("Choose the folders the request touches", card)
        self.assertNotIn("ask which folder", card)
        frontend = (repo / "docs" / "project-context" / "projects" / "frontend.md").read_text()
        backend = (repo / "docs" / "project-context" / "projects" / "backend" / "Sales.Api.md").read_text()
        self.assertIn("frontend/src/main.js", frontend)
        self.assertIn("screen /invoices", frontend)
        self.assertIn("screen /pos", frontend)
        self.assertIn("Behavior was not read", frontend)
        self.assertIn("api/invoices", backend)
        self.assertIn("Behavior was not read", backend)
        self.assertNotIn("PostInvoice", backend)
        self.assertIn("api/invoices", text)
        self.assertIn("PostInvoice", text)
        self.assertIn("Sales invoices for branch staff.", text)
        self.assertIn("[UNKNOWN]", text)
        self.assertNotIn("super-secret-value", text)
        self.assertNotIn("hunter2", text)
        self.assertNotIn("change-me", text)
        self.assertIn("SECRET_KEY", text)
        self.assertIn("API_URL", text)
        self.assertIn(".env", text)
        report = (repo / "docs" / "project-context" / "discovery-report.md").read_text()
        self.assertIn("1.2.1", report)
        state = (repo / "docs" / "project-context" / ".discovery.json").read_text()
        self.assertIn("toolkitVersion", state)
        self.assertIn("discoveredAt", state)
        self.assertNotIn("This product solves", text)

    def test_react_node_detection(self) -> None:
        repo = self.copy_fixture("react-node")
        before = snapshot(repo)
        result = run_discover(repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(before, snapshot(repo))
        text = context_text(repo)
        self.assertIn("React", text)
        self.assertIn("18.3.1", text)
        self.assertIn("Express", text)
        self.assertIn("/api/tasks", text)
        card = (repo / "docs" / "project-context" / "projects.md").read_text()
        self.assertIn("`./` is frontend and backend", card)
        root = (repo / "docs" / "project-context" / "projects" / "root.md").read_text()
        self.assertIn("/api/tasks", root)
        self.assertIn("server/index.js", root)
        self.assertIn("Behavior was not read", root)
        self.assertNotIn("ASP.NET Core", text)
        business = (repo / "docs" / "project-context" / "business-domains.md").read_text()
        self.assertIn("[UNKNOWN]", business)

    def test_flutter_detection(self) -> None:
        repo = self.copy_fixture("flutter-app")
        result = run_discover(repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        text = context_text(repo)
        self.assertIn("Flutter", text)
        self.assertIn("field_app", text)
        card = (repo / "docs" / "project-context" / "projects.md").read_text()
        self.assertIn("is frontend", card)
        self.assertIn("pubspec.yaml", card)
        self.assertNotIn("is backend", card)
        root = (repo / "docs" / "project-context" / "projects" / "root.md").read_text()
        self.assertIn("Behavior was not read", root)
        self.assertNotIn("is backend", root)
        self.assertNotIn("Express", text)

    def test_second_run_preserves_manual_edits(self) -> None:
        repo = self.copy_fixture("vue-aspnet")
        first = run_discover(repo)
        self.assertEqual(first.returncode, 0, first.stderr)
        business = repo / "docs" / "project-context" / "business-domains.md"
        business.write_text(business.read_text() + "\nMANUAL-NOTE-KEEP\n")
        controller = repo / "backend" / "Sales.Api" / "Controllers" / "CustomersController.cs"
        controller.write_text('[Route("api/customers")]\npublic class CustomersController {}\n')
        second = run_discover(repo)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("MANUAL-NOTE-KEEP", business.read_text())
        self.assertIn("api/customers", context_text(repo))
        self.assertIn("Preserved", second.stdout)

    def test_unchanged_repository_does_not_rewrite_markdown(self) -> None:
        repo = self.copy_fixture("flutter-app")
        self.assertEqual(run_discover(repo).returncode, 0)
        before = snapshot(repo / "docs" / "project-context", ".md")
        second = run_discover(repo)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("No structural change", second.stdout)
        self.assertEqual(before, snapshot(repo / "docs" / "project-context", ".md"))

    def test_other_stacks_are_named_from_their_manifests(self) -> None:
        repo = self.copy_fixture("mixed-stack")
        result = run_discover(repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        card = (repo / "docs" / "project-context" / "projects.md").read_text()
        self.assertIn("Go", card)
        self.assertIn("`shop/` is backend", card)
        self.assertIn("Laravel", card)
        text = context_text(repo)
        self.assertIn("/api/cost", text)
        self.assertIn("Gin", text)

    def test_refuses_output_outside_repository(self) -> None:
        repo = self.copy_fixture("flutter-app")
        outside = repo.parent / "outside-docs"
        result = run_discover(repo, "--output", str(outside))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Refusing", result.stderr)
        self.assertFalse(outside.exists())


if __name__ == "__main__":
    unittest.main()
