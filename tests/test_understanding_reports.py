#!/usr/bin/env python3
"""Contract checks for developer proof reports after PI and Deep scans."""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEEP = ROOT / "skills" / "global" / "deep-project-intelligence"
PI = ROOT / "skills" / "global" / "project-intelligence"

FORBIDDEN = (
    "project is fully understood",
    "المشروع مفهوم بالكامل",
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class UnderstandingReportTests(unittest.TestCase):
    def test_pi_report_file_template_and_chat_requirement(self) -> None:
        skill = read(PI / "SKILL.md")
        reference = read(PI / "reference.md")
        self.assertIn("project-intelligence-report.md", skill)
        self.assertIn("project-intelligence-report.md", reference)
        self.assertIn("## 4. Developer proof report", reference)
        self.assertIn("paste a clear summary", reference.lower())
        self.assertIn("Cursor chat", skill)
        self.assertIn("Denominator source", reference)
        self.assertIn("Consistency check", reference)
        self.assertIn("Exists on disk?", reference)
        for phrase in FORBIDDEN:
            self.assertIn("fully understood", reference.lower())
        self.assertIn("merely because the scan finished", skill)

    def test_deep_report_file_template_and_chat_requirement(self) -> None:
        skill = read(DEEP / "SKILL.md")
        reference = read(DEEP / "reference.md")
        self.assertIn("project-understanding-report.md", skill)
        self.assertIn("## 18. Developer proof report", reference)
        self.assertIn("paste a clear summary", reference.lower())
        self.assertIn("Cursor chat", skill)
        self.assertIn("Denominator source", reference)
        self.assertIn("Consistency check", reference)
        self.assertIn("§18", skill)
        self.assertIn("merely because the scan finished", skill)
        self.assertIn("project-understanding-report.md", reference.split("### 3.14")[1].split("## 4.")[0])

    def test_workflows_require_proof_reports(self) -> None:
        workflows = read(ROOT / "skills" / "global" / "engineering-workflows" / "SKILL.md")
        self.assertIn("project-intelligence", workflows)
        self.assertIn("deep-project-intelligence", workflows)
        for folder, report in (
            (ROOT / "skills" / "global" / "project-intelligence", "project-intelligence-report.md"),
            (DEEP, "project-understanding-report.md"),
        ):
            skill = read(folder / "SKILL.md")
            self.assertIn(report, skill)
            self.assertIn("Cursor chat", skill)


if __name__ == "__main__":
    unittest.main()
