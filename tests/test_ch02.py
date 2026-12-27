"""Verify both chapter entry points and worked solutions.
Book: Chapter 2, section 2.4
Run: python tests/test_ch02.py
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ChapterTwo(unittest.TestCase):
    def test_isolated_handoff_and_rejection(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            chapter = Path(folder) / "ch02"
            shutil.copytree(ROOT / "ch02", chapter,
                            ignore=shutil.ignore_patterns("work", "out", "__pycache__"))
            upstream = Path(folder) / "input"
            upstream.mkdir()
            raw = (chapter / "start/order.json").read_bytes()
            (upstream / "order.json").write_bytes(raw)
            def call(*args: str | Path) -> subprocess.CompletedProcess:
                return subprocess.run([sys.executable, *args], cwd=chapter,
                                      capture_output=True, text=True)
            manifest = {"files": {"order.json": hashlib.sha256(raw).hexdigest()}}
            (upstream / "manifest.json").write_text(json.dumps(manifest))
            self.assertEqual(call("run.py", "--from", upstream).returncode, 0)
            self.assertEqual(call("check.py").returncode, 0)
            for name in ("orders.csv", "receipts.csv", "customers.json"):
                self.assertEqual((chapter / "out" / name).read_bytes(),
                                 (ROOT / "ch03/start" / name).read_bytes())
            (upstream / "order.json").write_bytes(raw + b" ")
            self.assertIn("manifest", call("run.py", "--from", upstream).stderr)
            modified = json.loads(raw)
            modified["requested_amount"] = modified.pop("requested")
            (chapter / "work/order.json").write_text(json.dumps(modified))
            self.assertIn("missing field: requested", call("run.py").stderr)
            self.assertIn("10000", (chapter / "out/orders.csv").read_text())

    def test_exact_claims(self) -> None:
        from decimal import Decimal
        from runpy import run_path
        decide = run_path(str(ROOT / "solutions/ch02/reimburse.py"))["decide"]
        for unit in ("dollars", "cents"):
            row = {"unit": unit, "currency": "USD"}
            with self.assertRaisesRegex(ValueError, "fractional cents"):
                decide(dict(row, amount=Decimal("1.00000000000000000000000000001")))
            exact = 123456789012345678901234567891
            result = decide(dict(row, amount=Decimal(exact)))
            self.assertEqual(result["amount_cents"], exact * (100 if unit == "dollars" else 1))

    def test_solutions(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder)
            for subdir in ("ch02", "solutions/ch02"):
                shutil.copytree(ROOT / subdir, copy / subdir,
                                ignore=shutil.ignore_patterns("work", "out", "__pycache__"))
            def run(script: str) -> list[str]:
                return subprocess.check_output([sys.executable, script], cwd=copy,
                                               text=True).splitlines()
            lines = run("solutions/ch02/rename.py")
            self.assertEqual(lines, ["stopped: missing field: requested",
                                     "order_id,requested_cents,currency", "TR-104,10000,USD",
                                     "checked 3 files against work and manifest"])
            self.assertFalse((copy / "ch02/work").exists())
            self.assertFalse((copy / "ch02/out").exists())
            input_path = copy / "ch02/challenge/reimbursements.json"
            original = input_path.read_bytes()
            reports = [json.loads(line) for line in run("solutions/ch02/reimburse.py")]
            self.assertEqual([r["source"] for r in reports], json.loads(original))
            self.assertEqual(input_path.read_bytes(), original)
            self.assertIsNone(reports[1]["source"]["received_at"])
            self.assertNotIn("received_at", reports[2]["source"])
            self.assertEqual([r["decision"] for r in reports], [
                {"amount_cents": 37, "currency": "USD", "received_utc": "2026-09-30T22:15:00+00:00"},
                {"amount_cents": 3700, "currency": "USD", "received_utc": None},
                {"hold": "missing unit; request the original amount unit"},
                {"hold": "missing UTC offset; request the offset for this receipt"},
            ])


if __name__ == "__main__":
    unittest.main()
