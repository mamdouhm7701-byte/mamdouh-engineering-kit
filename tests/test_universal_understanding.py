#!/usr/bin/env python3
"""Contract checks for the universal project understanding upgrade. Standard library only."""

from __future__ import annotations

import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEEP = ROOT / "skills" / "global" / "deep-project-intelligence"
ADAPTERS = DEEP / "adapters"
PI = ROOT / "skills" / "global" / "project-intelligence"

REQUIRED_ADAPTERS = (
    "README.md",
    "generic.md",
    "aspnet-core.md",
    "nestjs.md",
    "laravel.md",
    "django.md",
    "fastapi.md",
    "spring.md",
    "flutter.md",
    "react-nextjs.md",
    "go.md",
)

REFERENCE_HEADINGS = (
    "## 10. Evidence Claim Schema",
    "## 11. Multi-Dimension Coverage",
    "## 12. Middleware and Framework Component Registry",
    "## 13. Runtime Execution Trace Template",
    "## 14. Business-to-Code Traceability",
    "## 15. Independent Auditor (Phase 11)",
    "## 16. Adaptive Deliverables and Project Profile",
    "## 17. Framework Adapter Selection",
)

SAFETY = (
    "read-only git commands only",
    "Do not record author emails",
    "Do not run install, build, migration, or start commands",
    "Never write `100%` understanding",
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class UniversalUnderstandingTests(unittest.TestCase):
    def test_ac1_skill_has_phases_0_to_11_and_stays_under_500_lines(self) -> None:
        skill = read(DEEP / "SKILL.md")
        self.assertLessEqual(len(skill.splitlines()), 500)
        phases = re.findall(r"^## Phase (\d+) — ", skill, flags=re.M)
        self.assertEqual([str(i) for i in range(12)], phases)
        self.assertIn("adapters/", skill)
        self.assertIn("[reference.md](reference.md)", skill)
        for phrase in SAFETY:
            self.assertIn(phrase.lower(), skill.lower(), msg=phrase)
        self.assertIn("Do not force a project into ERP", skill)

    def test_ac2_reference_defines_evidence_coverage_middleware_auditor(self) -> None:
        reference = read(DEEP / "reference.md")
        for heading in REFERENCE_HEADINGS:
            self.assertIn(heading, reference)
        self.assertIn("Missing / Not Implemented", reference)
        self.assertIn("Potential Gap", reference)
        self.assertIn("downgrade", reference.lower())
        questions = reference.split("## 12. Middleware and Framework Component Registry")[1].split("## 13.")[0]
        self.assertGreaterEqual(len(re.findall(r"^\d+\. ", questions, flags=re.M)), 15)
        self.assertIn("in Phase 11, after Phase 10 docs exist", reference)
        # Team-grade sections preserved
        for heading in (
            "## 5. Team-Grade Documentation Standard",
            "## 6. Domain Language and Status Catalog",
            "## 7. History Evidence",
            "## 8. Onboarding Deliverables",
            "## 9. Comprehension Self-Test",
        ):
            self.assertIn(heading, reference)

    def test_ac3_adapters_exist_with_investigation_sections(self) -> None:
        for name in REQUIRED_ADAPTERS:
            path = ADAPTERS / name
            self.assertTrue(path.is_file(), msg=name)
            text = read(path)
            self.assertIn("kit:mamdouh-engineering-kit", text)
            if name == "README.md":
                self.assertIn("starting points", text.lower())
                continue
            for section in ("Bootstrap and lifecycle", "Middleware / pipeline", "Runtime tracing"):
                self.assertIn(section, text, msg=f"{name}: {section}")

    def test_ac5_workflows_pi_and_agent_wire_phases(self) -> None:
        workflows = read(ROOT / "skills" / "global" / "engineering-workflows" / "SKILL.md")
        agent = read(ROOT / "agents" / "documentation-engineer.md")
        pi = read(PI / "SKILL.md")
        deep = read(DEEP / "SKILL.md")
        self.assertIn("deep-project-intelligence", workflows)
        self.assertIn("Phase 0", deep)
        self.assertIn("Phase 11", deep)
        self.assertIn("adapters/", deep)
        self.assertIn("Phases 0–11", agent)
        self.assertIn("deep-project-intelligence", pi)
        self.assertIn("Phases 0–11", pi)

    def test_inventory_and_discover_have_no_working_tree_diff(self) -> None:
        self.assertTrue((DEEP / "inventory.py").is_file())
        self.assertTrue((PI / "discover.py").is_file())
        result = subprocess.run(
            [
                "git",
                "diff",
                "--quiet",
                "HEAD",
                "--",
                "skills/global/deep-project-intelligence/inventory.py",
                "skills/global/project-intelligence/discover.py",
            ],
            cwd=ROOT,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg="inventory.py/discover.py must stay unchanged")

    def test_manual_registry_recovery_lives_in_reference_section_1_1(self) -> None:
        reference = read(DEEP / "reference.md")
        self.assertIn("### 1.1 Checkpoint and manual-registry recovery", reference)
        self.assertIn("Requires Further Investigation", reference)
        skill = read(DEEP / "SKILL.md")
        self.assertIn("§1.1", skill)
        self.assertIn("working tree, the index, or a branch", skill)
        self.assertIn("Not Started`, `Discovered`, `Opened`, `Partially Analyzed`, or `Requires Further Investigation`", skill)

    def test_i1_knowledge_state_artifacts_exist(self) -> None:
        self.assertTrue((DEEP / "project_state.py").is_file())
        self.assertTrue((DEEP / "state-templates" / "README.md").is_file())
        self.assertTrue((DEEP / "state-templates" / "schemas.md").is_file())
        self.assertTrue((DEEP / "state-templates" / "empty" / "id_sequences.json").is_file())
        self.assertTrue((DEEP / "roles" / "README.md").is_file())
        skill = read(DEEP / "SKILL.md")
        self.assertIn("project_state.py", skill)
        self.assertIn("not required", skill.lower())
        reference = read(DEEP / "reference.md")
        self.assertIn("## 19. Knowledge State", reference)
        sequences = read(DEEP / "state-templates" / "empty" / "id_sequences.json")
        self.assertIn('"sequences"', sequences)

    def test_operation_first_artifacts_exist(self) -> None:
        skill = read(DEEP / "SKILL.md")
        self.assertIn("operation_first", skill)
        self.assertIn("Operation-First Intelligence", skill)
        self.assertIn("## Phase 0", skill)
        self.assertIn("## Phase 11", skill)
        reference = read(DEEP / "reference.md")
        self.assertIn("## 21. Operation-First Intelligence", reference)
        self.assertTrue(
            (DEEP / "state-templates" / "operation-backlog.template.md").is_file()
        )
        self.assertNotRegex(skill, r"\bAmany\b")
        self.assertNotRegex(reference, r"\bAmany\b")

    def test_i2_verification_freshness_artifacts_exist(self) -> None:
        self.assertTrue((DEEP / "state-templates" / "empty" / "verifications.json").is_file())
        self.assertTrue((DEEP / "roles" / "verification.md").is_file())
        reference = read(DEEP / "reference.md")
        self.assertIn("## 20. Verification & Freshness", reference)
        self.assertIn("check-freshness", reference)
        self.assertIn("record-verification", reference)
        skill = read(DEEP / "SKILL.md")
        self.assertIn("check-freshness", skill)
        schemas = read(DEEP / "state-templates" / "schemas.md")
        self.assertIn("verifications.json", schemas)
        ps = read(DEEP / "project_state.py")
        self.assertIn("def check_freshness", ps)
        self.assertIn("def record_verification", ps)
        self.assertIn("def write_verifier_pack", ps)


if __name__ == "__main__":
    unittest.main()
