#!/usr/bin/env python3
"""Operation-First Intelligence — AC-A1…AC-A10 (stdlib only).

Most Operation-First behavior is instructional (SKILL/reference). Tests prove
presence of required contracts and compatibility; they do not claim a Python
tracer exists.
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEEP = ROOT / "skills" / "global" / "deep-project-intelligence"
PI = ROOT / "skills" / "global" / "project-intelligence"
WF = ROOT / "skills" / "global" / "engineering-workflows" / "SKILL.md"
PS = DEEP / "project_state.py"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def run_ps(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(PS), *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )


FORBIDDEN_ATTRIBUTION = re.compile(
    r"\b(Amany|amany|Cursor_Project_Intelligence_Prompt)\b"
)


class OperationFirstTests(unittest.TestCase):
    def test_ac_a1_operation_first_spine_in_skill(self) -> None:
        skill = read(DEEP / "SKILL.md")
        self.assertIn("operation_first", skill)
        self.assertIn("Operation-First Intelligence", skill)
        self.assertIn("Operation Investigation Loop", skill)
        self.assertIn("Operation Backlog", skill)
        self.assertIn("Business Impact Prioritization", skill)
        # Spine stages A–E present
        for marker in (
            "A — Repository Discovery",
            "B — Domain and layer map",
            "D — Critical Operation Selection",
            "E — Operation Investigation Loop",
        ):
            self.assertIn(marker, skill)
        self.assertLessEqual(len(skill.splitlines()), 500)

    def test_ac_a2_operation_first_is_default(self) -> None:
        skill = read(DEEP / "SKILL.md")
        self.assertIn("`operation_first`", skill)
        self.assertIn("**Default** for Deep Project Intelligence", skill)
        self.assertIn("`full`", skill)
        # Phases 0–11 still present for opt-in full path
        for n in range(0, 12):
            self.assertIn(f"## Phase {n}", skill)
        self.assertIn(
            "If mode is `full`, ignore this spine and use Phases 0–11 below in order.",
            skill,
        )
        ref = read(DEEP / "reference.md")
        self.assertIn("**Default** whenever the user runs Deep Project Intelligence", ref)
        self.assertIn("**`full`** only when the user explicitly asks", ref)
        wf = read(WF)
        self.assertIn("Default `operation_first`", wf)

    def test_ac_a3_reference_backlog_and_predicate(self) -> None:
        ref = read(DEEP / "reference.md")
        self.assertIn("## 21. Operation-First Intelligence", ref)
        self.assertIn("operation-backlog.md", ref)
        self.assertIn("### 21.5 Operation completion predicate", ref)
        self.assertIn("### 21.9 Architect Documentation Pack", ref)
        self.assertIn("PROJECT_OVERVIEW.md", ref)
        self.assertIn("CROSS_MODULE_FLOWS.md", ref)
        self.assertIn("Modules/", ref)
        self.assertIn("`Documentation/`", ref)
        skill = read(DEEP / "SKILL.md")
        self.assertIn("Architect Documentation Pack", skill)
        self.assertIn("Documentation/", skill)
        for dim in (
            "Frontend path",
            "API path",
            "Authorization path",
            "Backend execution path",
            "Database reads/writes",
            "Background processing",
            "Integration effects",
            "Inventory effects",
            "Accounting",
            "Error and recovery",
            "Cross-module",
        ):
            self.assertIn(dim, ref)
        self.assertTrue((DEEP / "state-templates" / "operation-backlog.template.md").is_file())

    def test_ac_a4_continuous_context_and_resume(self) -> None:
        skill = read(DEEP / "SKILL.md")
        self.assertIn("Investigation Context", skill)
        self.assertIn("Resume.", skill)
        ref = read(DEEP / "reference.md")
        self.assertIn("### 21.7 Resume and Investigation Context", ref)
        self.assertIn("do not invent prior chat memory", ref.lower())
        self.assertIn("check-freshness", ref)

    def test_ac_a5_business_impact_prioritization(self) -> None:
        skill = read(DEEP / "SKILL.md")
        self.assertIn("Business Impact Prioritization", skill)
        self.assertIn("critical business operations over minor utilities", skill)
        ref = read(DEEP / "reference.md")
        self.assertIn("Prefer critical operations over minor utilities", ref)

    def test_ac_a6_high_risk_checklist(self) -> None:
        ref = read(DEEP / "reference.md")
        for term in (
            "financial calculations",
            "inventory and balances",
            "authentication",
            "multi-tenancy",
            "data deletion",
            "offline synchronization",
        ):
            self.assertIn(term, ref)

    def test_ac_a7_i1_i2_integrity_language(self) -> None:
        ref = read(DEEP / "reference.md")
        self.assertIn("### 21.8 I1/I2 integrity (optional helpers; unchanged contracts)", ref)
        self.assertIn("Freshness never auto-rejects", ref)
        self.assertIn("Only `record-verification` sets verified", ref)
        skill = read(DEEP / "SKILL.md")
        self.assertIn("must not self-stamp `verified`", skill)
        # project_state still has the enforcement functions
        ps = read(PS)
        self.assertIn("def check_freshness", ps)
        self.assertIn("def record_verification", ps)
        self.assertIn("VER_RESULTS", ps)

    def test_ac_a8_no_new_permanent_agents(self) -> None:
        agents = ROOT / "agents"
        before = {p.name for p in agents.glob("*.md")} if agents.is_dir() else set()
        # Operation-First must not require a new agent file named for operations
        self.assertFalse((agents / "operation-first.md").exists())
        self.assertFalse((agents / "operation-investigator.md").exists())
        self.assertEqual(
            before,
            {p.name for p in agents.glob("*.md")} if agents.is_dir() else set(),
        )

    def test_ac_a9_pi_and_scanners_unchanged_contract(self) -> None:
        pi_skill = read(PI / "SKILL.md")
        self.assertNotIn("operation_first", pi_skill)
        self.assertTrue((PI / "discover.py").is_file())
        self.assertTrue((DEEP / "inventory.py").is_file())
        # Git cleanliness of frozen scanners is checked in universal suite;
        # here assert discover still has refuse-outside behavior string.
        discover = read(PI / "discover.py")
        self.assertIn("outside", discover.lower())

    def test_ac_a10_kit_paths_cited_and_no_personal_attribution(self) -> None:
        for path in (
            DEEP / "SKILL.md",
            DEEP / "reference.md",
            DEEP / "state-templates" / "operation-backlog.template.md",
            WF,
        ):
            text = read(path)
            self.assertIsNone(
                FORBIDDEN_ATTRIBUTION.search(text),
                msg=f"Personal/historical attribution found in {path}",
            )
        self.assertIn("§21", read(DEEP / "SKILL.md"))
        self.assertIn("operation_first", read(WF))

    def test_auto_select_critical_operations_without_staged_confirmation(self) -> None:
        skill = read(DEEP / "SKILL.md")
        self.assertIn("Select every major operation family found in evidence", skill)
        self.assertIn("Do not stop early — auto-continue", skill)
        self.assertIn("do not ask “should I continue?”", skill)
        self.assertNotIn("Present candidates to the user for confirmation", skill)
        ref = read(DEEP / "reference.md")
        self.assertIn("Auto-select every major operation family found in evidence and proceed", ref)
        self.assertNotIn("User confirmation required", ref)
        freeze = read(ROOT / "docs" / "architecture" / "understanding-first-freeze.md")
        self.assertIn("Success criterion", freeze)
        self.assertIn("Freeze", freeze)

    def test_coverage_depth_requires_overrides_and_enforcement(self) -> None:
        skill = read(DEEP / "SKILL.md")
        self.assertIn("open each document-type override", skill)
        self.assertIn("checked", skill.lower())
        self.assertIn("discarded", skill.lower())
        self.assertIn("coverage-depth", read(DEEP / "reference.md").lower() or "Coverage-depth")
        ref = read(DEEP / "reference.md")
        self.assertIn("Coverage-depth test", ref)
        self.assertIn("Invocation vs enforcement", ref)
        self.assertIn("Module-family rule", ref)
        self.assertIn("Idempotency", ref)
        self.assertIn("create and delete", ref.lower())
        self.assertIn("Facade / job honesty", ref)
        self.assertIn("Multi-`SaveChanges`", ref)
        self.assertIn("Orphan procedures", ref)
        self.assertIn("Deployable apps as modules", ref)
        self.assertIn("Organization / identity ops", ref)
        self.assertIn("Host bootstrap", ref)
        self.assertIn("AI conversation path", ref)
        self.assertIn("Document create validation depth", ref)
        self.assertIn("Finance beyond cash vouchers", ref)
        self.assertIn("Mobile beyond one transaction type", ref)
        self.assertIn("Screen map for opened paths", ref)
        self.assertIn("Three-tier evidence labels", ref)
        self.assertIn("Body-traced", ref)
        self.assertIn("Call-site only", ref)
        self.assertIn("Partial-read honesty", ref)
        self.assertIn("Named results/errors", ref)
        self.assertIn("Post-save outcome", ref)
        self.assertIn("Balance / inventory / delete effect contract", ref)
        self.assertIn("four-way", ref)
        self.assertIn("Document-type card before long prose", ref)
        self.assertIn("Investigated gate = card + effect contract", ref)
        self.assertIn("Document-type index", ref)
        self.assertIn("Change blast radius", ref)
        self.assertIn("Flags + named errors in DOMAIN", ref)
        wf = read(DEEP / "state-templates" / "module-pack" / "WORKFLOWS.md")
        self.assertIn("Document-type cards", wf)
        self.assertIn("Effect contract", wf)
        self.assertIn("Document-type index", read(DEEP / "state-templates" / "module-pack" / "Modules-README.md"))
        self.assertIn("If you change X", read(DEEP / "state-templates" / "module-pack" / "INTEGRATION.md"))
        self.assertIn("Branch / tenant flags", read(DEEP / "state-templates" / "module-pack" / "DOMAIN.md"))
        self.assertIn("Before changing stock, balance, or delete", read(ROOT / "docs" / "GUIDE.md"))
        self.assertIn("foreign-tree", ref)
        self.assertIn("Organization admin ops", skill)
        self.assertIn("AI chat stream", skill)
        self.assertIn("AI stream/SSE", skill)
        self.assertIn("Mobile create/edit/delete/bulk", skill)
        self.assertIn("Depth before breadth", skill)
        self.assertIn("one** selection pass", skill)
        self.assertIn("Pass 1", skill)
        self.assertIn("Speed of execution", skill)
        self.assertIn("compact", skill.lower())
        self.assertIn("Single projection", skill)
        ref = read(DEEP / "reference.md")
        self.assertIn("#### Depth before breadth", ref)
        self.assertIn("#### Projection gate", ref)
        self.assertIn("schedules a job", ref)
        self.assertIn("### 21.10 Speed of execution", ref)
        self.assertIn("Investigation write budget", ref)
        self.assertIn("Compact trace contract", ref)
        self.assertIn("Single projection", ref)
        self.assertIn("#### Pass 2 parallelism", ref)
        self.assertIn("### 21.11 Incremental code intelligence", ref)
        self.assertIn("### 21.12 Fact-completeness bar", ref)
        self.assertIn("benchmark-topic-catalog.md", ref)
        self.assertIn("Single seed source", ref)
        self.assertIn("Standard sales create+delete checklist", ref)
        self.assertIn("Purchase + inventory-beyond-stocktaking", ref)
        self.assertIn("Finance checklist (create is not enough)", ref)
        self.assertIn("Warehouse **transfer**", ref)
        self.assertIn("Topic coverage", ref)
        self.assertIn("ConnectionStrings **key names**", ref)
        self.assertIn("Fact checklist", ref)
        catalog = read(DEEP / "state-templates" / "benchmark-topic-catalog.md")
        self.assertIn("Purchase **return**", catalog)
        self.assertIn("Authenticate / login", catalog)
        self.assertIn("Storage / warehouse **transfer**", catalog)
        self.assertIn("SSE", catalog)
        self.assertIn("Daily developer map", catalog)
        self.assertIn("VUE_APP_*", catalog)
        self.assertIn("Enumerate registered tool", catalog)
        self.assertIn("Done bar (all three layers)", catalog)
        self.assertIn("IsPurchaseCreatePath", catalog)
        self.assertIn("Read / copy / settings / lookup routes", read(DEEP / "state-templates" / "module-pack" / "API_AND_UI.md"))
        self.assertIn("Daily map bar", ref)
        self.assertIn("Done bar", ref)
        self.assertIn("Document-ops parity alone is not done", skill)
        self.assertIn("benchmark-topic-catalog.md", read(ROOT / "docs" / "architecture" / "understanding-first-freeze.md"))
        self.assertNotRegex(catalog, FORBIDDEN_ATTRIBUTION)
        self.assertIn("benchmark-topic-catalog.md", skill)
        self.assertIn("benchmark-topic-catalog.md", read(ROOT / "README.md"))
        self.assertIn("Topic coverage (covered/partial/missing)", read(ROOT / "README.md"))
        self.assertIn("intelligence_index.py", skill)
        self.assertLessEqual(len(skill.splitlines()), 500)

    def test_unknown_not_silently_complete(self) -> None:
        skill = read(DEEP / "SKILL.md")
        self.assertIn("never silently complete", skill)
        ref = read(DEEP / "reference.md")
        self.assertIn("Unknown stays unknown", ref)
        for status in (
            "not_started",
            "in_progress",
            "partially_investigated",
            "investigated",
            "blocked",
        ):
            self.assertIn(status, ref)

    def test_backlog_template_references_i1_ids_only(self) -> None:
        tmpl = read(DEEP / "state-templates" / "operation-backlog.template.md")
        self.assertIn("Claim IDs", tmpl)
        self.assertIn("do not duplicate claim bodies", tmpl.lower())
        self.assertIn("operation_first", tmpl)

    def test_fresh_operation_first_init_with_i1_state(self) -> None:
        """Fresh repo: inventory + optional state + backlog template copy path."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "app"
            repo.mkdir()
            (repo / "src").mkdir()
            (repo / "src" / "main.py").write_text("print(1)\n", encoding="utf-8")
            self.assertEqual(run_ps("init", str(repo)).returncode, 0)
            state = repo / "docs" / "deep-analysis" / "state"
            self.assertTrue((state / "claims.json").is_file())
            self.assertTrue((state / "verifications.json").is_file())
            # Agent would copy template; simulate projection-safe create
            deep = repo / "docs" / "deep-analysis"
            deep.mkdir(parents=True, exist_ok=True)
            backlog = deep / "operation-backlog.md"
            backlog.write_text(
                read(DEEP / "state-templates" / "operation-backlog.template.md"),
                encoding="utf-8",
            )
            self.assertIn("Operation Backlog", backlog.read_text(encoding="utf-8"))
            # Application source untouched by state init
            self.assertEqual((repo / "src" / "main.py").read_text(encoding="utf-8"), "print(1)\n")
            # Resume simulation: backlog + claim survive
            claim = run_ps(
                "add-claim",
                str(repo),
                "--title",
                "op-claim",
                "--description",
                "d",
                "--category",
                "Business Rule",
                "--module",
                "Sales",
            )
            self.assertEqual(claim.returncode, 0, msg=claim.stderr)
            text = backlog.read_text(encoding="utf-8")
            text = text.replace("| OP-EXAMPLE |", f"| OP-TEST | Post | Sales | critical | confirmed | in_progress | | {claim.stdout.strip()} | | | | Trace API | |")
            backlog.write_text(text, encoding="utf-8")
            self.assertIn(claim.stdout.strip(), backlog.read_text(encoding="utf-8"))
            self.assertIn("claims.json", str(state / "claims.json"))

    def test_i2_freshness_still_scoped_not_reject(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "app"
            repo.mkdir()
            (repo / "src").mkdir()
            src = repo / "src" / "a.py"
            src.write_text("x=1\n", encoding="utf-8")
            self.assertEqual(run_ps("init", str(repo)).returncode, 0)
            clm = run_ps(
                "add-claim",
                str(repo),
                "--title",
                "t",
                "--description",
                "d",
                "--category",
                "Architecture",
                "--module",
                "core",
            )
            self.assertEqual(clm.returncode, 0)
            cid = clm.stdout.strip()
            ev = run_ps(
                "add-evidence",
                str(repo),
                "--path",
                "src/a.py",
                "--supports",
                cid,
                "--layer",
                "backend",
            )
            self.assertEqual(ev.returncode, 0)
            src.write_text("x=2\n", encoding="utf-8")
            fr = run_ps("check-freshness", str(repo))
            self.assertEqual(fr.returncode, 0, msg=fr.stderr)
            import json

            claims = json.loads(
                (repo / "docs" / "deep-analysis" / "state" / "claims.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertNotEqual(claims["claims"][0]["verification_status"], "rejected")


if __name__ == "__main__":
    unittest.main()
