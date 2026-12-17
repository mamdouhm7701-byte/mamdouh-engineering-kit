#!/usr/bin/env python3
"""Incremental DPI intelligence index + freshness tests (stdlib only)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEEP = ROOT / "skills" / "global" / "deep-project-intelligence"
PS = DEEP / "project_state.py"
IDX = DEEP / "intelligence_index.py"
INV = DEEP / "inventory.py"


def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)


def run_ps(*args: str) -> subprocess.CompletedProcess[str]:
    return run([sys.executable, str(PS), *args])


def run_idx(*args: str) -> subprocess.CompletedProcess[str]:
    return run([sys.executable, str(IDX), *args])


class IncrementalIntelligenceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "app"
        self.repo.mkdir()
        (self.repo / "README.md").write_text("app\n", encoding="utf-8")
        src = self.repo / "src"
        src.mkdir()
        self.facade = src / "BalanceFacade.cs"
        self.job = src / "BalanceJob.cs"
        self.other = src / "Unrelated.cs"
        self.sql = self.repo / "db" / "procs.sql"
        self.sql.parent.mkdir()
        self.facade.write_text(
            "public class BalanceFacade {\n"
            "  public void UpdateItemBalance() { BalanceJob.Execute(); }\n"
            "}\n",
            encoding="utf-8",
        )
        self.job.write_text(
            "public class BalanceJob {\n"
            "  public static void Execute() { /* write store */ }\n"
            "}\n",
            encoding="utf-8",
        )
        self.other.write_text(
            "public class Unrelated {\n  public void Ping() {}\n}\n",
            encoding="utf-8",
        )
        self.sql.write_text(
            "CREATE PROCEDURE dbo.ReverseItemBalance AS BEGIN SELECT 1 END\n"
            "CREATE PROCEDURE dbo.UsedProc AS BEGIN SELECT 1 END\n",
            encoding="utf-8",
        )
        (src / "Caller.cs").write_text(
            "public class Caller {\n"
            '  void Go() { var x = new SqlCommand(); x.CommandText = "UsedProc"; }\n'
            "}\n",
            encoding="utf-8",
        )
        self.state = self.repo / "docs" / "deep-analysis" / "state"
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0, msg="init failed")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_01_unchanged_files_reuse_index(self) -> None:
        first = run_idx("update", str(self.repo))
        self.assertEqual(first.returncode, 0, msg=first.stderr)
        idx1 = json.loads((self.state / "repo_index.json").read_text(encoding="utf-8"))
        self.assertGreater(idx1["stats"]["reindexed"], 0)
        second = run_idx("update", str(self.repo))
        self.assertEqual(second.returncode, 0, msg=second.stderr)
        idx2 = json.loads((self.state / "repo_index.json").read_text(encoding="utf-8"))
        self.assertEqual(idx2["stats"]["reindexed"], 0)
        self.assertGreater(idx2["stats"]["reused"], 0)
        self.assertEqual(idx1["files"]["src/BalanceJob.cs"]["content_fingerprint"], idx2["files"]["src/BalanceJob.cs"]["content_fingerprint"])

    def test_02_changed_files_reindex(self) -> None:
        self.assertEqual(run_idx("update", str(self.repo)).returncode, 0)
        self.job.write_text(
            "public class BalanceJob {\n  public static void Execute() { /* changed */ }\n}\n",
            encoding="utf-8",
        )
        self.assertEqual(run_idx("update", str(self.repo)).returncode, 0)
        idx = json.loads((self.state / "repo_index.json").read_text(encoding="utf-8"))
        self.assertEqual(idx["stats"]["reindexed"], 1)
        self.assertIn("Execute", json.dumps(json.loads((self.state / "symbol_index.json").read_text(encoding="utf-8"))))

    def test_03_shared_method_change_invalidates_dependents(self) -> None:
        self.assertEqual(run_idx("update", str(self.repo)).returncode, 0)
        claim_a = run_ps(
            "add-claim",
            str(self.repo),
            "--title",
            "job-write",
            "--description",
            "job writes",
            "--category",
            "Background Job",
            "--module",
            "Inventory",
        )
        self.assertEqual(claim_a.returncode, 0, msg=claim_a.stderr)
        claim_b = run_ps(
            "add-claim",
            str(self.repo),
            "--title",
            "facade-schedules",
            "--description",
            "facade calls job",
            "--category",
            "Service",
            "--module",
            "Sales",
        )
        self.assertEqual(claim_b.returncode, 0)
        cid_a = claim_a.stdout.strip()
        cid_b = claim_b.stdout.strip()
        self.assertEqual(
            run_ps(
                "add-evidence",
                str(self.repo),
                "--path",
                "src/BalanceJob.cs",
                "--supports",
                cid_a,
                "--symbol",
                "Execute",
                "--layer",
                "job",
            ).returncode,
            0,
        )
        self.assertEqual(
            run_ps(
                "add-evidence",
                str(self.repo),
                "--path",
                "src/BalanceFacade.cs",
                "--supports",
                cid_b,
                "--symbol",
                "UpdateItemBalance",
                "--layer",
                "backend",
            ).returncode,
            0,
        )
        # Mark verified then change shared job body
        ver = run_ps(
            "record-verification",
            str(self.repo),
            "--claim",
            cid_b,
            "--result",
            "verified",
            "--rationale",
            "ok",
            "--reinspected-paths",
            "src/BalanceFacade.cs",
        )
        self.assertEqual(ver.returncode, 0, msg=ver.stderr)
        self.job.write_text(
            "public class BalanceJob {\n  public static void Execute() { /* broke */ }\n}\n",
            encoding="utf-8",
        )
        fresh = run_ps("check-freshness", str(self.repo), "--write-report")
        self.assertEqual(fresh.returncode, 0, msg=fresh.stderr)
        report = json.loads(fresh.stdout)
        self.assertIn("src/BalanceJob.cs", report["path_events"])
        self.assertIn(cid_a, report["affected_claim_ids"])
        # Facade depends on BalanceJob.Execute via call graph → transitive
        self.assertIn("src/BalanceFacade.cs", report.get("transitive_paths", []))
        claims = json.loads((self.state / "claims.json").read_text(encoding="utf-8"))
        by_id = {c["id"]: c for c in claims["claims"]}
        self.assertEqual(by_id[cid_b]["verification_status"], "stale")
        self.assertNotEqual(by_id[cid_b].get("freshness"), "fresh")

    def test_04_sql_change_invalidates_callers(self) -> None:
        self.assertEqual(run_idx("update", str(self.repo)).returncode, 0)
        claim = run_ps(
            "add-claim",
            str(self.repo),
            "--title",
            "uses-proc",
            "--description",
            "d",
            "--category",
            "Stored Procedure",
            "--module",
            "Sales",
        )
        cid = claim.stdout.strip()
        self.assertEqual(
            run_ps(
                "add-evidence",
                str(self.repo),
                "--path",
                "src/Caller.cs",
                "--supports",
                cid,
                "--symbol",
                "Go",
                "--layer",
                "backend",
            ).returncode,
            0,
        )
        self.assertEqual(
            run_ps(
                "add-evidence",
                str(self.repo),
                "--path",
                "db/procs.sql",
                "--supports",
                cid,
                "--symbol",
                "UsedProc",
                "--layer",
                "database",
            ).returncode,
            0,
        )
        self.sql.write_text(
            "CREATE PROCEDURE dbo.ReverseItemBalance AS BEGIN SELECT 1 END\n"
            "CREATE PROCEDURE dbo.UsedProc AS BEGIN SELECT 2 END\n",
            encoding="utf-8",
        )
        fresh = run_ps("check-freshness", str(self.repo), "--write-report")
        self.assertEqual(fresh.returncode, 0, msg=fresh.stderr)
        report = json.loads(fresh.stdout)
        self.assertIn("db/procs.sql", report["path_events"])
        self.assertIn(cid, report["affected_claim_ids"])
        self.assertIn("src/Caller.cs", report.get("transitive_paths", []))

    def test_05_unrelated_module_retains_valid_evidence(self) -> None:
        self.assertEqual(run_idx("update", str(self.repo)).returncode, 0)
        claim_u = run_ps(
            "add-claim",
            str(self.repo),
            "--title",
            "unrelated",
            "--description",
            "d",
            "--category",
            "Service",
            "--module",
            "Other",
        ).stdout.strip()
        claim_j = run_ps(
            "add-claim",
            str(self.repo),
            "--title",
            "job",
            "--description",
            "d",
            "--category",
            "Background Job",
            "--module",
            "Inventory",
        ).stdout.strip()
        ev_u = run_ps(
            "add-evidence",
            str(self.repo),
            "--path",
            "src/Unrelated.cs",
            "--supports",
            claim_u,
            "--symbol",
            "Ping",
        ).stdout.strip()
        run_ps(
            "add-evidence",
            str(self.repo),
            "--path",
            "src/BalanceJob.cs",
            "--supports",
            claim_j,
            "--symbol",
            "Execute",
        )
        self.job.write_text(
            "public class BalanceJob {\n  public static void Execute() { /* x */ }\n}\n",
            encoding="utf-8",
        )
        fresh = run_ps("check-freshness", str(self.repo))
        self.assertEqual(fresh.returncode, 0, msg=fresh.stderr)
        report = json.loads(fresh.stdout)
        self.assertNotIn(claim_u, report["affected_claim_ids"])
        found = run_ps("find-evidence", str(self.repo), "--path", "src/Unrelated.cs", "--symbol", "Ping")
        self.assertEqual(found.returncode, 0)
        self.assertIn(ev_u, found.stdout)

    def test_06_stale_never_presented_as_verified(self) -> None:
        claim = run_ps(
            "add-claim",
            str(self.repo),
            "--title",
            "c",
            "--description",
            "d",
            "--category",
            "Service",
            "--module",
            "Sales",
        ).stdout.strip()
        run_ps(
            "add-evidence",
            str(self.repo),
            "--path",
            "src/BalanceJob.cs",
            "--supports",
            claim,
            "--symbol",
            "Execute",
        )
        self.assertEqual(
            run_ps(
                "record-verification",
                str(self.repo),
                "--claim",
                claim,
                "--result",
                "verified",
                "--rationale",
                "ok",
                "--reinspected-paths",
                "src/BalanceJob.cs",
            ).returncode,
            0,
        )
        self.job.write_text("public class BalanceJob { public static void Execute() {} }\n", encoding="utf-8")
        run_ps("check-freshness", str(self.repo))
        claims = json.loads((self.state / "claims.json").read_text(encoding="utf-8"))
        row = claims["claims"][0]
        self.assertEqual(row["verification_status"], "stale")
        self.assertNotEqual(row["verification_status"], "verified")

    def test_07_parallel_doc_locks_do_not_overwrite(self) -> None:
        a = run_ps("doc-lock", str(self.repo), "--module", "Sales")
        self.assertEqual(a.returncode, 0, msg=a.stderr)
        b = run_ps("doc-lock", str(self.repo), "--module", "Sales")
        self.assertNotEqual(b.returncode, 0)
        self.assertEqual(run_ps("doc-lock", str(self.repo), "--module", "Sales", "--release").returncode, 0)
        c = run_ps("doc-lock", str(self.repo), "--module", "Sales")
        self.assertEqual(c.returncode, 0)

    def test_08_shared_method_evidence_reuse(self) -> None:
        run_ps(
            "add-evidence",
            str(self.repo),
            "--path",
            "src/BalanceJob.cs",
            "--supports",
            "",
            "--symbol",
            "Execute",
        )
        found = run_ps(
            "find-evidence",
            str(self.repo),
            "--path",
            "src/BalanceJob.cs",
            "--symbol",
            "Execute",
        )
        self.assertEqual(found.returncode, 0)
        self.assertTrue(found.stdout.strip().startswith("EVD-"))
        # Second module should reuse the same valid evidence id rather than requiring a new investigation
        ids = found.stdout.strip().splitlines()
        self.assertEqual(len(ids), 1)

    def test_09_full_audit_bypasses_reuse(self) -> None:
        claim = run_ps(
            "add-claim",
            str(self.repo),
            "--title",
            "c",
            "--description",
            "d",
            "--category",
            "Service",
            "--module",
            "Sales",
        ).stdout.strip()
        run_ps(
            "add-evidence",
            str(self.repo),
            "--path",
            "src/Unrelated.cs",
            "--supports",
            claim,
            "--symbol",
            "Ping",
        )
        run_ps(
            "record-verification",
            str(self.repo),
            "--claim",
            claim,
            "--result",
            "verified",
            "--rationale",
            "ok",
            "--reinspected-paths",
            "src/Unrelated.cs",
        )
        fresh = run_ps("check-freshness", str(self.repo), "--full-audit", "--write-report")
        self.assertEqual(fresh.returncode, 0, msg=fresh.stderr)
        report = json.loads(fresh.stdout)
        self.assertTrue(report.get("full_audit"))
        self.assertIn(claim, report["affected_claim_ids"])
        claims = json.loads((self.state / "claims.json").read_text(encoding="utf-8"))
        self.assertEqual(claims["claims"][0]["verification_status"], "stale")
        evidence = json.loads((self.state / "evidence.json").read_text(encoding="utf-8"))
        self.assertEqual(evidence["evidence"][0]["validity"], "needs_revalidation")
        # Stale/needs_revalidation must not be returned as reusable
        found = run_ps("find-evidence", str(self.repo), "--path", "src/Unrelated.cs", "--symbol", "Ping")
        self.assertEqual(found.stdout.strip(), "")

    def test_10_depth_sections_still_present(self) -> None:
        ref = (DEEP / "reference.md").read_text(encoding="utf-8")
        self.assertIn("### 21.5 Operation completion predicate", ref)
        self.assertIn("### 21.9 Architect Documentation Pack", ref)
        blob = ((DEEP / "SKILL.md").read_text(encoding="utf-8") + ref).lower()
        self.assertIn("incremental", blob)
        self.assertIn("intelligence_index", blob)

    def test_11_orphan_procedure_is_candidate_not_hard_claim(self) -> None:
        self.assertEqual(run_idx("update", str(self.repo)).returncode, 0)
        sql = json.loads((self.state / "sql_index.json").read_text(encoding="utf-8"))
        by_name = {p["name"]: p for p in sql["procedures"]}
        self.assertTrue(by_name["ReverseItemBalance"].get("orphan_candidate"))
        caveat = by_name["ReverseItemBalance"].get("orphan_caveat", "").lower()
        self.assertIn("reflection", caveat)
        self.assertIn("dynamic sql", caveat)
        self.assertFalse(by_name["UsedProc"].get("orphan_candidate"))

    def test_12_metrics_recorded(self) -> None:
        metrics = run_ps(
            "record-metrics",
            str(self.repo),
            "--json",
            json.dumps(
                {
                    "files_indexed": 4,
                    "files_reindexed": 1,
                    "evidence_reused": 2,
                    "evidence_invalidated": 1,
                }
            ),
        )
        self.assertEqual(metrics.returncode, 0, msg=metrics.stderr)
        doc = json.loads((self.state / "run_metrics.json").read_text(encoding="utf-8"))
        self.assertEqual(len(doc["runs"]), 1)
        self.assertEqual(doc["runs"][0]["evidence_reused"], 2)

    def test_13_inventory_hooks_index(self) -> None:
        inv = run([sys.executable, str(INV), str(self.repo)])
        self.assertEqual(inv.returncode, 0, msg=inv.stderr + inv.stdout)
        self.assertTrue((self.state / "repo_index.json").is_file())


if __name__ == "__main__":
    unittest.main()
