#!/usr/bin/env python3
"""Contract checks for the team-grade documentation instructions. Standard library only."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEEP = ROOT / "skills" / "global" / "deep-project-intelligence"
PI = ROOT / "skills" / "global" / "project-intelligence"
DOCS = ROOT / "docs"

ONBOARDING = (
    "getting-started.md",
    "lifecycles.md",
    "screens-catalog.md",
    "jobs-catalog.md",
    "reports-catalog.md",
    "change-playbooks.md",
)
PI_FILES = (
    "domain-glossary.md",
    "history-evidence.md",
    "getting-started.md",
    "lifecycles.md",
    "catalogs.md",
    "change-playbooks.md",
    "comprehension-test.md",
    "project-intelligence-report.md",
)
SAFETY = (
    "read-only git commands only",
    "Do not record author emails",
    "Do not run install, build, migration, or start commands",
    "Never write `100%` understanding",
)
GUIDE_TOKENS = (
    "domain-glossary.md",
    "history-evidence.md",
    "comprehension-test.md",
    "getting-started.md",
    "change-playbooks.md",
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class TeamGradeDocsTests(unittest.TestCase):
    def test_ac1_deep_reference_defines_sections_and_skill_keeps_nine_phases(self) -> None:
        reference = read(DEEP / "reference.md")
        for heading in (
            "## 5. Team-Grade Documentation Standard",
            "## 6. Domain Language and Status Catalog",
            "## 7. History Evidence",
            "## 8. Onboarding Deliverables",
            "## 9. Comprehension Self-Test",
        ):
            self.assertIn(heading, reference)
        module_section = reference.split("## 5. Team-Grade Documentation Standard")[1].split("## 6.")[0]
        self.assertEqual(len(re.findall(r"^\d\. \*\*", module_section, flags=re.M)), 9)

        skill = read(DEEP / "SKILL.md")
        self.assertLessEqual(len(skill.splitlines()), 500)
        self.assertEqual(len(re.findall(r"^## Phase \d+ — ", skill, flags=re.M)), 12)
        self.assertIn("reference.md](reference.md)", skill)
        self.assertIn("§5", skill)
        self.assertIn("§6", skill)
        self.assertIn("§7", skill)
        self.assertIn("§8", skill)
        self.assertIn("§9", skill)
        self.assertIn("in Phase 11, after Phase 10 docs exist", reference)

    def test_ac2_project_intelligence_links_its_own_reference(self) -> None:
        skill = read(PI / "SKILL.md")
        self.assertIn("[reference.md](reference.md)", skill)
        self.assertLessEqual(len(skill.splitlines()), 500)
        reference = read(PI / "reference.md")
        for name in PI_FILES:
            self.assertIn(name, reference)
            self.assertIn(name, skill)
        self.assertIn("Write only under `docs/project-context/`", reference)
        self.assertIn("<!-- project-intelligence:manual -->", skill)
        self.assertIn("regenerate `README.md`", reference)

    def test_ac3_safety_statements_in_skill_and_reference_separately(self) -> None:
        pairs = (
            ("deep skill", DEEP / "SKILL.md"),
            ("deep reference", DEEP / "reference.md"),
            ("project-intelligence skill", PI / "SKILL.md"),
            ("project-intelligence reference", PI / "reference.md"),
        )
        for label, path in pairs:
            lowered = read(path).lower()
            for phrase in SAFETY:
                self.assertIn(phrase.lower(), lowered, msg=f"{label}: {phrase}")
        self.assertIn("Never run `git checkout`", read(DEEP / "reference.md"))
        self.assertIn("Never run `git checkout`", read(PI / "reference.md"))

    def test_ac4_new_deliverables_are_listed_and_audited(self) -> None:
        reference = read(DEEP / "reference.md")
        skill = read(DEEP / "SKILL.md")
        unified_list = reference.split("## 4. Deliverables Under `docs/unified/`")[1].split("## 5.")[0]
        self.assertIn("glossary-and-status-catalog.md", unified_list)
        for name in ONBOARDING:
            self.assertIn(name, unified_list)
            self.assertIn(name, skill)
        audit = reference.split("### 3.14 `final-audit.md`")[1].split("## 4.")[0]
        for token in ("glossary-and-status-catalog.md", "history-evidence.md", "getting-started.md", "comprehension-test.md"):
            self.assertIn(token, audit)

    def test_ac3_comprehension_rules_prevent_easy_or_inflated_scores(self) -> None:
        for path in (DEEP / "reference.md", PI / "reference.md"):
            text = read(path)
            self.assertIn("40%", text)
            self.assertIn("fresh set", text)
            self.assertIn("Never reuse a question", text)
            self.assertIn("State the first-pass score even when it is low", text)

    def test_ac5_guides_and_changelog_name_team_grade_files(self) -> None:
        targets = (
            ROOT / "README.md",
            DOCS / "usage.md",
            ROOT / "kit-guide-ar.html",
            ROOT / "CHANGELOG.md",
        )
        for path in targets:
            text = read(path)
            for token in GUIDE_TOKENS:
                self.assertIn(token, text, msg=f"{path.name}: {token}")
        pdf = DOCS / "kit-guide-ar.pdf"
        self.assertTrue(pdf.is_file())
        self.assertGreater(pdf.stat().st_size, 1000)

    def test_documentation_standards_allows_na_team_grade_stubs(self) -> None:
        rule = read(ROOT / "rules" / "documentation-standards.mdc")
        self.assertIn("N/A — not present in repository", rule)
        self.assertIn("team-grade", rule)

    def test_workflows_and_agent_name_team_grade_deliverables(self) -> None:
        workflows = read(ROOT / "skills" / "global" / "engineering-workflows" / "SKILL.md")
        agent = read(ROOT / "agents" / "documentation-engineer.md")
        pi = read(ROOT / "skills" / "global" / "project-intelligence" / "SKILL.md")
        self.assertIn("project-intelligence", workflows)
        standard = read(ROOT / "skills" / "global" / "project-intelligence" / "reference.md")
        for text in (standard, agent):
            self.assertIn("team-grade", text.lower())
        for text in (pi, agent):
            self.assertIn("comprehension", text.lower())


if __name__ == "__main__":
    unittest.main()
