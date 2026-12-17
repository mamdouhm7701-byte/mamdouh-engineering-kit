#!/usr/bin/env python3
"""The terminal pre-push hook blocks a push without a passing test and a matching review."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "skills" / "global" / "engineering-workflows" / "pre-push"


def git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        text=True,
        capture_output=True,
        check=False,
    )


def run_hook(repo: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["sh", str(HOOK)],
        cwd=repo,
        stdin=subprocess.DEVNULL,
        text=True,
        capture_output=True,
        check=False,
    )


class PrePushTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.repo = Path(directory.name) / "repo"
        self.repo.mkdir()
        self.assertEqual(git(self.repo, "init").returncode, 0)
        git(self.repo, "config", "user.email", "kit@example.com")
        git(self.repo, "config", "user.name", "kit")
        (self.repo / "readme.txt").write_text("task\n")
        self.assertEqual(git(self.repo, "add", "readme.txt").returncode, 0)
        self.assertEqual(git(self.repo, "commit", "-m", "task").returncode, 0)
        self.head = git(self.repo, "rev-parse", "HEAD").stdout.strip()

    def test_blocks_when_test_and_review_are_missing(self) -> None:
        result = run_hook(self.repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("push blocked", result.stderr)

    def test_blocks_when_the_test_command_fails(self) -> None:
        (self.repo / ".git" / "engineering-kit-test-command").write_text("exit 1\n")
        (self.repo / ".git" / "engineering-kit-review").write_text(f"{self.head}\n0\n0\n")
        result = run_hook(self.repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("test command failed", result.stderr)

    def test_blocks_when_the_review_is_for_another_commit(self) -> None:
        (self.repo / ".git" / "engineering-kit-test-command").write_text("exit 0\n")
        (self.repo / ".git" / "engineering-kit-review").write_text("abc123\n0\n0\n")
        result = run_hook(self.repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("HEAD", result.stderr)

    def test_allows_push_when_the_test_passes_and_the_review_matches(self) -> None:
        (self.repo / ".git" / "engineering-kit-test-command").write_text("exit 0\n")
        (self.repo / ".git" / "engineering-kit-review").write_text(f"{self.head}\n0\n0\n")
        result = run_hook(self.repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("test passed", result.stderr)


if __name__ == "__main__":
    unittest.main()
