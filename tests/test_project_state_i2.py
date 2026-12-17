#!/usr/bin/env python3
"""I2 tests for project_state.py — verification & freshness (stdlib only)."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEEP = ROOT / "skills" / "global" / "deep-project-intelligence"
PS = DEEP / "project_state.py"


def run_ps(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(PS), *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )


def sha256_file(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


class ProjectStateI2Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "app"
        self.repo.mkdir()
        (self.repo / "README.md").write_text("app\n", encoding="utf-8")
        (self.repo / "src").mkdir()
        self.src_a = self.repo / "src" / "service_a.py"
        self.src_b = self.repo / "src" / "service_b.py"
        self.src_a.write_text("def save():\n    return 1\n", encoding="utf-8")
        self.src_b.write_text("def other():\n    return 2\n", encoding="utf-8")
        self.state = self.repo / "docs" / "deep-analysis" / "state"
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _add_claim(self, title: str) -> str:
        result = run_ps(
            "add-claim",
            str(self.repo),
            "--title",
            title,
            "--description",
            f"desc-{title}",
            "--category",
            "Business Rule",
            "--module",
            "Sales",
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        return result.stdout.strip()

    def _add_evidence(self, path: str, supports: str, **extra: str) -> str:
        args = [
            "add-evidence",
            str(self.repo),
            "--path",
            path,
            "--supports",
            supports,
            "--symbol",
            extra.get("symbol", "save"),
            "--layer",
            extra.get("layer", "backend"),
        ]
        result = run_ps(*args)
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        return result.stdout.strip()

    def test_ac_i2_1_add_evidence_fingerprints_and_deps(self) -> None:
        claim = self._add_claim("posts-stock")
        evd = self._add_evidence("src/service_a.py", claim)
        self.assertEqual(evd, "EVD-0001")
        evidence = json.loads((self.state / "evidence.json").read_text(encoding="utf-8"))
        row = evidence["evidence"][0]
        self.assertEqual(row["id"], "EVD-0001")
        self.assertEqual(row["content_fingerprint"], sha256_file(self.src_a))
        self.assertTrue(row["path_fingerprint"].startswith("sha256:"))
        self.assertEqual(row["validity"], "valid")
        self.assertEqual(row["supports_claim_ids"], [claim])
        deps = json.loads((self.state / "claim_deps.json").read_text(encoding="utf-8"))
        self.assertEqual(len(deps["deps"]), 1)
        self.assertEqual(deps["deps"][0]["claim_id"], claim)
        self.assertIn("src/service_a.py", deps["deps"][0]["paths"])
        self.assertIn(evd, deps["deps"][0]["evidence_ids"])
        claims = json.loads((self.state / "claims.json").read_text(encoding="utf-8"))
        self.assertIn(evd, claims["claims"][0]["evidence_ids"])
        seq = json.loads((self.state / "id_sequences.json").read_text(encoding="utf-8"))
        self.assertEqual(seq["sequences"]["EVD"], 1)

    def test_ac_i2_2_scoped_invalidation_on_change(self) -> None:
        c1 = self._add_claim("dependent")
        c2 = self._add_claim("unrelated")
        self._add_evidence("src/service_a.py", c1)
        self._add_evidence("src/service_b.py", c2)
        self.src_a.write_text("def save():\n    return 99\n", encoding="utf-8")
        result = run_ps("check-freshness", str(self.repo))
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        report = json.loads(result.stdout)
        self.assertIn(c1, report["affected_claim_ids"])
        self.assertNotIn(c2, report["affected_claim_ids"])
        claims = json.loads((self.state / "claims.json").read_text(encoding="utf-8"))
        by_id = {c["id"]: c for c in claims["claims"]}
        self.assertEqual(by_id[c1]["freshness"], "possibly_stale")
        self.assertEqual(by_id[c1]["verification_status"], "unverified")
        self.assertEqual(by_id[c2]["freshness"], "fresh")
        self.assertEqual(by_id[c2]["verification_status"], "unverified")
        evidence = json.loads((self.state / "evidence.json").read_text(encoding="utf-8"))
        by_path = {e["path"]: e for e in evidence["evidence"]}
        self.assertEqual(by_path["src/service_a.py"]["validity"], "content_changed")
        self.assertEqual(by_path["src/service_b.py"]["validity"], "valid")

    def test_ac_i2_3_delete_verified_becomes_stale_not_rejected(self) -> None:
        claim = self._add_claim("verified-delete")
        self._add_evidence("src/service_a.py", claim)
        ver = run_ps(
            "record-verification",
            str(self.repo),
            "--claim",
            claim,
            "--result",
            "verified",
            "--rationale",
            "saw save",
            "--reinspected-paths",
            "src/service_a.py",
        )
        self.assertEqual(ver.returncode, 0, msg=ver.stderr)
        self.src_a.unlink()
        result = run_ps("check-freshness", str(self.repo))
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        claims = json.loads((self.state / "claims.json").read_text(encoding="utf-8"))
        row = claims["claims"][0]
        self.assertEqual(row["freshness"], "stale")
        self.assertEqual(row["verification_status"], "stale")
        self.assertNotEqual(row["verification_status"], "rejected")
        evidence = json.loads((self.state / "evidence.json").read_text(encoding="utf-8"))
        self.assertEqual(evidence["evidence"][0]["validity"], "path_missing")
        # History preserved
        vers = json.loads((self.state / "verifications.json").read_text(encoding="utf-8"))
        self.assertEqual(len(vers["decisions"]), 1)
        self.assertEqual(vers["decisions"][0]["result"], "verified")

    def test_ac_i2_partially_verified_content_change_stale(self) -> None:
        claim = self._add_claim("partial")
        self._add_evidence("src/service_a.py", claim)
        ver = run_ps(
            "record-verification",
            str(self.repo),
            "--claim",
            claim,
            "--result",
            "partially_verified",
            "--rationale",
            "partial",
            "--reinspected-paths",
            "src/service_a.py",
        )
        self.assertEqual(ver.returncode, 0, msg=ver.stderr)
        self.src_a.write_text("changed\n", encoding="utf-8")
        result = run_ps("check-freshness", str(self.repo))
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        claims = json.loads((self.state / "claims.json").read_text(encoding="utf-8"))
        row = claims["claims"][0]
        self.assertEqual(row["verification_status"], "stale")
        self.assertEqual(row["freshness"], "stale")

    def test_ac_i2_4_freshness_never_auto_verifies_or_rejects(self) -> None:
        claim = self._add_claim("no-auto")
        self._add_evidence("src/service_a.py", claim)
        self.src_a.write_text("mutated\n", encoding="utf-8")
        result = run_ps("check-freshness", str(self.repo))
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        claims = json.loads((self.state / "claims.json").read_text(encoding="utf-8"))
        row = claims["claims"][0]
        self.assertNotIn(row["verification_status"], {"verified", "rejected", "conflicted", "partially_verified"})
        # Direct verified without record-verification is not available via freshness
        bad = run_ps(
            "record-verification",
            str(self.repo),
            "--claim",
            claim,
            "--result",
            "stale",
            "--rationale",
            "nope",
            "--reinspected-paths",
            "src/service_a.py",
        )
        self.assertNotEqual(bad.returncode, 0)

    def test_ac_i2_4_record_verification_applies_statuses(self) -> None:
        claim = self._add_claim("verify-me")
        self._add_evidence("src/service_a.py", claim)
        ver = run_ps(
            "record-verification",
            str(self.repo),
            "--claim",
            claim,
            "--result",
            "verified",
            "--rationale",
            "ok",
            "--reinspected-paths",
            "src/service_a.py",
        )
        self.assertEqual(ver.returncode, 0, msg=ver.stderr)
        self.assertEqual(ver.stdout.strip(), "VER-0001")
        claims = json.loads((self.state / "claims.json").read_text(encoding="utf-8"))
        self.assertEqual(claims["claims"][0]["verification_status"], "verified")
        self.assertEqual(claims["claims"][0]["freshness"], "fresh")
        self.assertIsNotNone(claims["claims"][0]["last_verified_at"])
        # Second decision preserves history
        rej = run_ps(
            "record-verification",
            str(self.repo),
            "--claim",
            claim,
            "--result",
            "rejected",
            "--rationale",
            "later false",
            "--reinspected-paths",
            "src/service_a.py",
        )
        self.assertEqual(rej.returncode, 0, msg=rej.stderr)
        vers = json.loads((self.state / "verifications.json").read_text(encoding="utf-8"))
        self.assertEqual(len(vers["decisions"]), 2)
        self.assertEqual(vers["decisions"][0]["id"], "VER-0001")
        self.assertEqual(vers["decisions"][1]["result"], "rejected")
        evidence = json.loads((self.state / "evidence.json").read_text(encoding="utf-8"))
        self.assertEqual(len(evidence["evidence"]), 1)  # never discarded

    def test_ac_i2_5_verifier_pack_isolation(self) -> None:
        claim = self._add_claim("pack")
        self._add_evidence("src/service_a.py", claim)
        # Plant forbidden artifacts that must not be copied into the pack
        bench = self.state / "benchmark"
        bench.mkdir(parents=True)
        (bench / "requirements.json").write_text('{"secret":"expected"}\n', encoding="utf-8")
        (bench / "reconciliation.json").write_text('{"answers":[]}\n', encoding="utf-8")
        (self.state / "investigator_notes.md").write_text("investigator concluded X\n", encoding="utf-8")
        before_ver = json.loads((self.state / "id_sequences.json").read_text(encoding="utf-8"))[
            "sequences"
        ]["VER"]
        result = run_ps("write-verifier-pack", str(self.repo), "--claim", claim)
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        pack_dir = Path(result.stdout.strip())
        self.assertTrue(pack_dir.is_dir())
        self.assertTrue(pack_dir.name.startswith(f"VERPACK-{claim}-"))
        allowlist = (pack_dir / "allowlist.txt").read_text(encoding="utf-8")
        forbidden = (pack_dir / "forbidden.txt").read_text(encoding="utf-8")
        brief = (pack_dir / "brief.md").read_text(encoding="utf-8")
        manifest = json.loads((pack_dir / "pack_manifest.json").read_text(encoding="utf-8"))
        self.assertIn("src/service_a.py", allowlist)
        self.assertIn("benchmark/requirements.json", forbidden.replace("\\", "/"))
        self.assertIn("investigator_notes.md", forbidden)
        self.assertNotIn("investigator concluded", brief)
        self.assertNotIn('"secret"', brief)
        self.assertFalse(manifest["includes_benchmark_requirements"])
        self.assertFalse(manifest["includes_investigator_observed"])
        self.assertFalse(manifest["ver_sequence_consumed"])
        after_ver = json.loads((self.state / "id_sequences.json").read_text(encoding="utf-8"))[
            "sequences"
        ]["VER"]
        self.assertEqual(before_ver, after_ver)
        # Pack must not contain forbidden file bodies
        for name in ("requirements.json", "reconciliation.json", "investigator_notes.md"):
            self.assertFalse((pack_dir / name).exists(), msg=name)

    def test_ac_i2_6_migrate_i2_additive(self) -> None:
        claim = self._add_claim("keep-me")
        claims_before = (self.state / "claims.json").read_text(encoding="utf-8")
        # Simulate I1 state without verifications.json
        (self.state / "verifications.json").unlink()
        # Minimal pre-I2 evidence row
        evidence_path = self.state / "evidence.json"
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        evidence["evidence"].append(
            {
                "id": "EVD-0099",
                "kind": "source_excerpt",
                "path": "src/service_b.py",
                "supports_claim_ids": [claim],
            }
        )
        evidence_path.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
        # Bump sequence so allocate won't collide oddly
        seq = json.loads((self.state / "id_sequences.json").read_text(encoding="utf-8"))
        seq["sequences"]["EVD"] = 99
        (self.state / "id_sequences.json").write_text(json.dumps(seq, indent=2) + "\n", encoding="utf-8")

        result = run_ps("migrate-i2", str(self.repo))
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertTrue((self.state / "verifications.json").is_file())
        vers = json.loads((self.state / "verifications.json").read_text(encoding="utf-8"))
        self.assertEqual(vers["decisions"], [])
        self.assertEqual((self.state / "claims.json").read_text(encoding="utf-8"), claims_before)
        evidence_after = json.loads(evidence_path.read_text(encoding="utf-8"))
        row = next(e for e in evidence_after["evidence"] if e["id"] == "EVD-0099")
        self.assertEqual(row["validity"], "valid")
        self.assertEqual(row["layer"], "unknown")
        self.assertEqual(row["path"], "src/service_b.py")

    def test_ac_i2_7_corrupt_verifications_quarantine_and_repair(self) -> None:
        (self.state / "verifications.json").write_text("{not-json", encoding="utf-8")
        result = run_ps("validate", str(self.repo))
        self.assertNotEqual(result.returncode, 0)
        quarantines = list(self.state.glob("verifications.json.corrupt.*"))
        self.assertTrue(quarantines)
        repair = run_ps("repair", str(self.repo), "--store", "verifications", "--yes")
        self.assertEqual(repair.returncode, 0, msg=repair.stderr)
        vers = json.loads((self.state / "verifications.json").read_text(encoding="utf-8"))
        self.assertEqual(vers["decisions"], [])
        self.assertTrue(quarantines[0].is_file())

    def test_init_creates_verifications(self) -> None:
        self.assertTrue((self.state / "verifications.json").is_file())
        vers = json.loads((self.state / "verifications.json").read_text(encoding="utf-8"))
        self.assertEqual(vers["schema_version"], "pi-v2.0")
        self.assertEqual(vers["decisions"], [])

    def test_write_report_optional(self) -> None:
        claim = self._add_claim("report")
        self._add_evidence("src/service_a.py", claim)
        self.src_a.write_text("x\n", encoding="utf-8")
        result = run_ps("check-freshness", str(self.repo), "--write-report")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertTrue((self.state / "freshness_report.json").is_file())
        report = json.loads((self.state / "freshness_report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["candidate_moves"], [])

    def test_new_files_do_not_stale_claims(self) -> None:
        claim = self._add_claim("stable")
        self._add_evidence("src/service_a.py", claim)
        (self.repo / "src" / "brand_new.py").write_text("print('new')\n", encoding="utf-8")
        result = run_ps("check-freshness", str(self.repo))
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        claims = json.loads((self.state / "claims.json").read_text(encoding="utf-8"))
        self.assertEqual(claims["claims"][0]["freshness"], "fresh")
        self.assertEqual(claims["claims"][0]["verification_status"], "unverified")

    def test_roles_verification_brief_exists(self) -> None:
        brief = DEEP / "roles" / "verification.md"
        self.assertTrue(brief.is_file())
        text = brief.read_text(encoding="utf-8")
        self.assertIn("kit:mamdouh-engineering-kit", text)
        self.assertIn("FORBIDDEN", text)
        self.assertIn("record-verification", text)

    def test_record_verification_rejects_forbidden_and_missing_paths(self) -> None:
        claim = self._add_claim("gate")
        self._add_evidence("src/service_a.py", claim)
        forbidden = run_ps(
            "record-verification",
            str(self.repo),
            "--claim",
            claim,
            "--result",
            "verified",
            "--rationale",
            "leak",
            "--reinspected-paths",
            "docs/deep-analysis/state/benchmark/requirements.json",
        )
        self.assertNotEqual(forbidden.returncode, 0)
        self.assertIn("Forbidden", forbidden.stderr)
        missing = run_ps(
            "record-verification",
            str(self.repo),
            "--claim",
            claim,
            "--result",
            "verified",
            "--rationale",
            "gone",
            "--reinspected-paths",
            "src/does_not_exist.py",
        )
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("missing", missing.stderr.lower())

    def test_record_verification_rejects_stale_fingerprint(self) -> None:
        claim = self._add_claim("stale-fp")
        self._add_evidence("src/service_a.py", claim)
        self.src_a.write_text("mutated after evidence\n", encoding="utf-8")
        ver = run_ps(
            "record-verification",
            str(self.repo),
            "--claim",
            claim,
            "--result",
            "verified",
            "--rationale",
            "should fail",
            "--reinspected-paths",
            "src/service_a.py",
        )
        self.assertNotEqual(ver.returncode, 0)
        self.assertIn("fingerprint stale", ver.stderr)


if __name__ == "__main__":
    unittest.main()
