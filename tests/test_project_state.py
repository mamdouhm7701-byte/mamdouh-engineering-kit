#!/usr/bin/env python3
"""I1 tests for project_state.py — stdlib only."""

from __future__ import annotations

import json
import multiprocessing
import os
import subprocess
import sys
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEEP = ROOT / "skills" / "global" / "deep-project-intelligence"
PS = DEEP / "project_state.py"


def run_ps(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(PS), *args],
        cwd=cwd or ROOT,
        text=True,
        capture_output=True,
    )


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _mp_hold_lock(deep: str, state: str, ready: str, release: str) -> None:
    """Child process: hold WriteLock until release file appears."""
    import sys
    import time
    from pathlib import Path

    sys.path.insert(0, deep)
    import project_state as ps  # noqa: WPS433

    lock = ps.WriteLock(Path(state))
    lock.acquire()
    Path(ready).write_text("1", encoding="utf-8")
    while not Path(release).exists():
        time.sleep(0.02)
    lock.release()


def _mp_allocate_contender(ps_path: str, repo: str, result_path: str) -> None:
    import json
    import os
    import subprocess
    import sys
    from pathlib import Path

    env = os.environ.copy()
    # Fail-fast contention: do not wait for the holder to release.
    env["PROJECT_STATE_LOCK_WAIT"] = "0"
    completed = subprocess.run(
        [sys.executable, ps_path, "allocate", repo, "CLM"],
        text=True,
        capture_output=True,
        env=env,
    )
    Path(result_path).write_text(
        json.dumps({"code": completed.returncode, "stderr": completed.stderr}),
        encoding="utf-8",
    )


def _mp_add_claim_worker(
    ps_path: str,
    repo: str,
    ready_path: str,
    go_path: str,
    result_path: str,
    index: int,
) -> None:
    import json
    import subprocess
    import sys
    import time
    from pathlib import Path

    Path(ready_path).write_text("1", encoding="utf-8")
    while not Path(go_path).exists():
        time.sleep(0.01)
    completed = subprocess.run(
        [
            sys.executable,
            ps_path,
            "add-claim",
            repo,
            "--title",
            f"Title-{index}",
            "--description",
            f"Desc-{index}",
            "--category",
            "Architecture",
            "--module",
            "core",
        ],
        text=True,
        capture_output=True,
    )
    Path(result_path).write_text(
        json.dumps(
            {
                "code": completed.returncode,
                "stdout": completed.stdout.strip(),
                "stderr": completed.stderr,
            }
        ),
        encoding="utf-8",
    )


def _wait_file(path: Path, timeout: float = 15.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if path.exists():
            return True
        time.sleep(0.02)
    return False


class ProjectStateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "app"
        self.repo.mkdir()
        (self.repo / "README.md").write_text("app\n", encoding="utf-8")
        (self.repo / "src").mkdir()
        (self.repo / "src" / "main.py").write_text("print(1)\n", encoding="utf-8")
        self.state = self.repo / "docs" / "deep-analysis" / "state"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_ac_i1_1_init_creates_state(self) -> None:
        result = run_ps("init", str(self.repo))
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        for name in (
            "run.json",
            "id_sequences.json",
            "claims.json",
            "evidence.json",
            "claim_deps.json",
            "fingerprints.json",
            "aliases.json",
            "README.md",
        ):
            self.assertTrue((self.state / name).is_file(), msg=name)
        claims = json.loads((self.state / "claims.json").read_text(encoding="utf-8"))
        self.assertEqual(claims["schema_version"], "pi-v2.0")
        self.assertEqual(claims["claims"], [])
        seq = json.loads((self.state / "id_sequences.json").read_text(encoding="utf-8"))
        self.assertEqual(seq["schema_version"], "pi-v2.0")
        self.assertIn("sequences", seq)
        self.assertEqual(seq["sequences"]["CLM"], 0)
        self.assertEqual((self.repo / "src" / "main.py").read_text(encoding="utf-8"), "print(1)\n")
        self.assertFalse((self.repo / "src" / "state").exists())

    def test_ac_i1_2_monotonic_ids_nested_sequences(self) -> None:
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)
        a = run_ps("allocate", str(self.repo), "CLM")
        b = run_ps("allocate", str(self.repo), "CLM")
        self.assertEqual(a.returncode, 0, msg=a.stderr)
        self.assertEqual(b.returncode, 0, msg=b.stderr)
        self.assertEqual(a.stdout.strip(), "CLM-0001")
        self.assertEqual(b.stdout.strip(), "CLM-0002")
        seq = json.loads((self.state / "id_sequences.json").read_text(encoding="utf-8"))
        self.assertEqual(seq["sequences"]["CLM"], 2)

    def test_ac_i1_2_collision_refused(self) -> None:
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)
        claims_path = self.state / "claims.json"
        data = json.loads(claims_path.read_text(encoding="utf-8"))
        data["claims"].append(
            {
                "id": "CLM-0001",
                "title": "x",
                "description": "y",
                "category": "Architecture",
                "module": "core",
                "source_type": "implementation",
                "evidence_ids": [],
                "confidence": "low",
                "verification_status": "unverified",
                "freshness": "fresh",
                "source_fingerprint": "",
                "dependencies": [],
                "last_verified_at": None,
                "notes": "",
                "legacy_labels": {},
                "origin": {"run_id": None, "role": None, "benchmark_req_id": None},
            }
        )
        claims_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        seq = json.loads((self.state / "id_sequences.json").read_text(encoding="utf-8"))
        seq["sequences"]["CLM"] = 0
        (self.state / "id_sequences.json").write_text(json.dumps(seq, indent=2) + "\n", encoding="utf-8")
        result = run_ps("allocate", str(self.repo), "CLM")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), "CLM-0002")

    def test_ac_i1_3_invalid_json_quarantine(self) -> None:
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)
        claims = self.state / "claims.json"
        claims.write_text("{not-json", encoding="utf-8")
        result = run_ps("validate", str(self.repo))
        self.assertNotEqual(result.returncode, 0)
        quarantines = list(self.state.glob("claims.json.corrupt.*"))
        self.assertEqual(len(quarantines), 1)

    def test_ac_i1_3_schema_invalid_quarantine(self) -> None:
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)
        claims = self.state / "claims.json"
        claims.write_text(json.dumps({"claims": []}) + "\n", encoding="utf-8")
        result = run_ps("validate", str(self.repo))
        self.assertNotEqual(result.returncode, 0)
        quarantines = list(self.state.glob("claims.json.corrupt.*"))
        self.assertEqual(len(quarantines), 1)

    def test_ac_i1_4_lock_contention_excl(self) -> None:
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)
        lock = self.state / ".write.lock"
        lock.write_text(
            json.dumps({"pid": os.getpid(), "holder": "test", "created_at": utc_now()}),
            encoding="utf-8",
        )
        env = os.environ.copy()
        env["PROJECT_STATE_LOCK_WAIT"] = "0"
        result = subprocess.run(
            [sys.executable, str(PS), "allocate", str(self.repo), "EVD"],
            text=True,
            capture_output=True,
            env=env,
        )
        self.assertNotEqual(result.returncode, 0)

    def test_ac_i1_4_stale_lock_requires_force(self) -> None:
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)
        old = (datetime.now(timezone.utc) - timedelta(hours=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
        lock = self.state / ".write.lock"
        lock.write_text(
            json.dumps({"pid": 0, "holder": "test", "created_at": old}),
            encoding="utf-8",
        )
        blocked = run_ps("allocate", str(self.repo), "EVD")
        self.assertNotEqual(blocked.returncode, 0)
        self.assertTrue(lock.is_file())

    def test_ac_i1_4_unlock_force(self) -> None:
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)
        old = (datetime.now(timezone.utc) - timedelta(hours=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
        lock = self.state / ".write.lock"
        lock.write_text(
            json.dumps({"pid": 0, "holder": "test", "created_at": old}),
            encoding="utf-8",
        )
        unlocked = run_ps("unlock", str(self.repo), "--force")
        self.assertEqual(unlocked.returncode, 0, msg=unlocked.stderr)
        self.assertFalse(lock.exists())
        alloc = run_ps("allocate", str(self.repo), "EVD")
        self.assertEqual(alloc.returncode, 0, msg=alloc.stderr)
        self.assertEqual(alloc.stdout.strip(), "EVD-0001")

    def test_ac_i1_4_concurrent_acquire(self) -> None:
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)

        def allocate_once() -> int:
            return run_ps("allocate", str(self.repo), "CLM").returncode

        with ThreadPoolExecutor(max_workers=2) as pool:
            codes = list(pool.map(lambda _: allocate_once(), range(2)))
        self.assertTrue(any(c == 0 for c in codes))
        # At least one should succeed; both may succeed sequentially after lock release.
        self.assertTrue(all(c == 0 for c in codes) or codes.count(0) >= 1)
        seq = json.loads((self.state / "id_sequences.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(seq["sequences"]["CLM"], 1)

    def test_multiprocess_lock_exclusivity(self) -> None:
        """Exactly one holder; other OS processes contend and fail; lock reusable after release."""
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)
        sync = Path(self.tmp.name) / "lock_sync"
        sync.mkdir()
        ready = sync / "ready"
        release = sync / "release"
        results_dir = sync / "results"
        results_dir.mkdir()

        ctx = multiprocessing.get_context("spawn")
        holder = ctx.Process(
            target=_mp_hold_lock,
            args=(str(DEEP), str(self.state), str(ready), str(release)),
        )
        holder.start()
        self.assertTrue(_wait_file(ready), msg="holder never signaled lock acquisition")

        contenders = []
        for i in range(3):
            result_path = results_dir / f"{i}.json"
            proc = ctx.Process(
                target=_mp_allocate_contender,
                args=(str(PS), str(self.repo), str(result_path)),
            )
            contenders.append((proc, result_path))
            proc.start()
        for proc, result_path in contenders:
            proc.join(timeout=15)
            self.assertFalse(proc.is_alive(), msg="contender did not exit")
            self.assertTrue(result_path.is_file(), msg=f"missing result {result_path}")
            payload = json.loads(result_path.read_text(encoding="utf-8"))
            self.assertNotEqual(payload["code"], 0, msg=payload.get("stderr"))
            self.assertIn("Lock", payload["stderr"])

        release.write_text("1", encoding="utf-8")
        holder.join(timeout=15)
        self.assertFalse(holder.is_alive(), msg="holder did not exit after release")
        self.assertFalse((self.state / ".write.lock").exists())

        after = run_ps("allocate", str(self.repo), "CLM")
        self.assertEqual(after.returncode, 0, msg=after.stderr)
        self.assertEqual(after.stdout.strip(), "CLM-0001")

    def test_add_claim_single_writelock_critical_section(self) -> None:
        """ID allocation and claim insertion share one WriteLock in source."""
        text = PS.read_text(encoding="utf-8")
        start = text.index("def add_claim(")
        rest = text[start + 1 :]
        end_rel = rest.index("\ndef ")
        body = text[start : start + 1 + end_rel]
        self.assertEqual(body.count("with WriteLock(state):"), 1)
        lock_at = body.index("with WriteLock(state):")
        seq_at = body.index('seq["sequences"]["CLM"]')
        append_at = body.index('claims_doc["claims"].append')
        seq_write = body.index("write_atomic(seq_path")
        claims_write = body.index("write_atomic(claims_path")
        self.assertLess(lock_at, seq_at)
        self.assertLess(lock_at, append_at)
        self.assertLess(lock_at, seq_write)
        self.assertLess(lock_at, claims_write)
        self.assertLess(seq_at, seq_write)
        self.assertLess(append_at, claims_write)

    def test_multiprocess_concurrent_add_claim_unique_ids(self) -> None:
        """Multiple OS processes add claims; all succeed with unique monotonic IDs."""
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)
        workers = 5
        sync = Path(self.tmp.name) / "claim_sync"
        sync.mkdir()
        go = sync / "go"
        ready_dir = sync / "ready"
        result_dir = sync / "results"
        ready_dir.mkdir()
        result_dir.mkdir()

        ctx = multiprocessing.get_context("spawn")
        procs = []
        for i in range(workers):
            proc = ctx.Process(
                target=_mp_add_claim_worker,
                args=(
                    str(PS),
                    str(self.repo),
                    str(ready_dir / str(i)),
                    str(go),
                    str(result_dir / f"{i}.json"),
                    i,
                ),
            )
            procs.append(proc)
            proc.start()

        for i in range(workers):
            self.assertTrue(_wait_file(ready_dir / str(i)), msg=f"worker {i} not ready")

        go.write_text("1", encoding="utf-8")
        for proc in procs:
            proc.join(timeout=30)
            self.assertFalse(proc.is_alive())

        ids: list[str] = []
        for i in range(workers):
            payload = json.loads((result_dir / f"{i}.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["code"], 0, msg=payload.get("stderr"))
            claim_id = payload["stdout"]
            self.assertRegex(claim_id, r"^CLM-\d{4}$")
            ids.append(claim_id)

        self.assertEqual(len(ids), workers)
        self.assertEqual(len(set(ids)), workers)
        self.assertEqual(sorted(ids), [f"CLM-{n:04d}" for n in range(1, workers + 1)])

        claims = json.loads((self.state / "claims.json").read_text(encoding="utf-8"))["claims"]
        self.assertEqual(len(claims), workers)
        stored_ids = sorted(c["id"] for c in claims)
        self.assertEqual(stored_ids, [f"CLM-{n:04d}" for n in range(1, workers + 1)])
        seq = json.loads((self.state / "id_sequences.json").read_text(encoding="utf-8"))
        self.assertEqual(seq["sequences"]["CLM"], workers)

    def test_ac_i1_5_knowledge_claims_required(self) -> None:
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)
        add = run_ps(
            "add-claim",
            str(self.repo),
            "--title",
            "Sample",
            "--description",
            "Desc",
            "--category",
            "Architecture",
            "--module",
            "core",
        )
        self.assertEqual(add.returncode, 0, msg=add.stderr)
        proj = run_ps("project", str(self.repo))
        self.assertEqual(proj.returncode, 0, msg=proj.stderr)
        claims_md = self.repo / "docs" / "deep-analysis" / "knowledge-claims.md"
        self.assertTrue(claims_md.is_file())
        text = claims_md.read_text(encoding="utf-8")
        self.assertIn("deep-analysis:projected-from-state", text)
        self.assertIn("CLM-0001", text)

    def test_ac_i1_5b_unmarked_evidence_registry_preserved(self) -> None:
        deep = self.repo / "docs" / "deep-analysis"
        deep.mkdir(parents=True)
        reg = deep / "evidence-registry.md"
        original = "# Legacy evidence\nKEEP_ME\n"
        reg.write_text(original, encoding="utf-8")
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)
        self.assertEqual(
            run_ps(
                "add-claim",
                str(self.repo),
                "--title",
                "Sample",
                "--description",
                "Desc",
                "--category",
                "Architecture",
                "--module",
                "core",
            ).returncode,
            0,
        )
        proj = run_ps("project", str(self.repo))
        self.assertEqual(proj.returncode, 0, msg=proj.stderr)
        self.assertEqual(reg.read_text(encoding="utf-8"), original)
        self.assertTrue((deep / "evidence-registry.projected.md").is_file())
        self.assertIn("warning", proj.stderr.lower() + proj.stdout.lower())

    def test_ac_i1_5c_manual_not_overwritten(self) -> None:
        deep = self.repo / "docs" / "deep-analysis"
        deep.mkdir(parents=True)
        reg = deep / "evidence-registry.md"
        original = "<!-- deep-analysis:manual -->\n# Manual\nKEEP\n"
        reg.write_text(original, encoding="utf-8")
        claims_md = deep / "knowledge-claims.md"
        claims_original = "<!-- deep-analysis:manual -->\n# Manual claims\nKEEP_CLAIMS\n"
        claims_md.write_text(claims_original, encoding="utf-8")
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)
        self.assertEqual(
            run_ps(
                "add-claim",
                str(self.repo),
                "--title",
                "Sample",
                "--description",
                "Desc",
                "--category",
                "Architecture",
                "--module",
                "core",
            ).returncode,
            0,
        )
        self.assertEqual(run_ps("project", str(self.repo)).returncode, 0)
        self.assertEqual(reg.read_text(encoding="utf-8"), original)
        self.assertEqual(claims_md.read_text(encoding="utf-8"), claims_original)
        self.assertTrue((deep / "knowledge-claims.projected.md").is_file())
        self.assertIn("CLM-0001", (deep / "knowledge-claims.projected.md").read_text(encoding="utf-8"))

    def test_ac_i1_5c_projected_evidence_may_update(self) -> None:
        deep = self.repo / "docs" / "deep-analysis"
        deep.mkdir(parents=True)
        reg = deep / "evidence-registry.md"
        reg.write_text("<!-- deep-analysis:projected-from-state -->\n# Old\n", encoding="utf-8")
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)
        self.assertEqual(
            run_ps(
                "add-claim",
                str(self.repo),
                "--title",
                "Sample",
                "--description",
                "Desc",
                "--category",
                "Architecture",
                "--module",
                "core",
            ).returncode,
            0,
        )
        self.assertEqual(run_ps("project", str(self.repo)).returncode, 0)
        text = reg.read_text(encoding="utf-8")
        self.assertIn("projected-from-state", text)
        self.assertIn("CLM-0001", text)

    def test_ac_i1_5c_knowledge_catalog_never_overwritten(self) -> None:
        deep = self.repo / "docs" / "deep-analysis"
        deep.mkdir(parents=True)
        catalog = deep / "knowledge-catalog.md"
        original = "# Catalog\nDO_NOT_TOUCH\n"
        catalog.write_text(original, encoding="utf-8")
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)
        self.assertEqual(
            run_ps(
                "add-claim",
                str(self.repo),
                "--title",
                "Sample",
                "--description",
                "Desc",
                "--category",
                "Architecture",
                "--module",
                "core",
            ).returncode,
            0,
        )
        self.assertEqual(run_ps("project", str(self.repo)).returncode, 0)
        self.assertEqual(catalog.read_text(encoding="utf-8"), original)

    def test_ac_i1_6_sync_fingerprints(self) -> None:
        deep = self.repo / "docs" / "deep-analysis"
        deep.mkdir(parents=True)
        checkpoint = {
            "files": {
                "src/main.py": {"sha256": "abc", "seen_sha256": "abc", "status": "Discovered"}
            }
        }
        (deep / ".checkpoint.json").write_text(json.dumps(checkpoint), encoding="utf-8")
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)
        sync = run_ps("sync-fingerprints", str(self.repo))
        self.assertEqual(sync.returncode, 0, msg=sync.stderr)
        fp = json.loads((self.state / "fingerprints.json").read_text(encoding="utf-8"))
        self.assertEqual(fp["files"]["src/main.py"]["sha256"], "abc")
        self.assertEqual(
            json.loads((deep / ".checkpoint.json").read_text(encoding="utf-8")),
            checkpoint,
        )

    def test_ac_i1_10_output_outside_rejected(self) -> None:
        outside = Path(self.tmp.name) / "outside"
        outside.mkdir()
        result = run_ps("init", str(self.repo), "--output", str(outside / "state"))
        self.assertNotEqual(result.returncode, 0)

    def test_ac_i1_10_symlink_escape_rejected(self) -> None:
        if not hasattr(os, "symlink"):
            self.skipTest("symlinks unavailable")
        outside = Path(self.tmp.name) / "escape_target"
        outside.mkdir()
        deep = self.repo / "docs" / "deep-analysis"
        deep.mkdir(parents=True)
        link = deep / "state"
        try:
            os.symlink(outside, link)
        except OSError:
            self.skipTest("symlink creation failed")
        result = run_ps("init", str(self.repo))
        self.assertNotEqual(result.returncode, 0)

    def test_ac_i1_11_claim_defaults_and_enum_reject(self) -> None:
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)
        ok = run_ps(
            "add-claim",
            str(self.repo),
            "--title",
            "Sample",
            "--description",
            "Desc",
            "--category",
            "Architecture",
            "--module",
            "core",
        )
        self.assertEqual(ok.returncode, 0, msg=ok.stderr)
        claims = json.loads((self.state / "claims.json").read_text(encoding="utf-8"))["claims"][0]
        self.assertEqual(claims["verification_status"], "unverified")
        self.assertEqual(claims["evidence_ids"], [])
        self.assertEqual(claims["dependencies"], [])
        self.assertEqual(claims["confidence"], "low")
        self.assertEqual(claims["freshness"], "fresh")
        bad = run_ps(
            "add-claim",
            str(self.repo),
            "--title",
            "Bad",
            "--description",
            "Desc",
            "--category",
            "NotACategory",
            "--module",
            "core",
        )
        self.assertNotEqual(bad.returncode, 0)

    def test_ac_i1_12_repair_keeps_quarantine(self) -> None:
        self.assertEqual(run_ps("init", str(self.repo)).returncode, 0)
        claims = self.state / "claims.json"
        claims.write_text("{broken", encoding="utf-8")
        self.assertNotEqual(run_ps("validate", str(self.repo)).returncode, 0)
        quarantines = list(self.state.glob("claims.json.corrupt.*"))
        self.assertEqual(len(quarantines), 1)
        repaired = run_ps("repair", str(self.repo), "--store", "claims", "--yes")
        self.assertEqual(repaired.returncode, 0, msg=repaired.stderr)
        data = json.loads(claims.read_text(encoding="utf-8"))
        self.assertEqual(data["schema_version"], "pi-v2.0")
        self.assertEqual(data["claims"], [])
        self.assertTrue(quarantines[0].is_file())


if __name__ == "__main__":
    unittest.main()
