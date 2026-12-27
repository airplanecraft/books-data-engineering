"""Exercise both entry paths and the independent practice answers.
Book: Chapter 4, section 4.6
Run: python -m unittest discover -s tests -p test_ch04.py
"""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def run(*arguments: str) -> str:
    return subprocess.check_output([sys.executable, *arguments], cwd=ROOT, text=True)


class Reconciliation(unittest.TestCase):
    def test_checkpoint(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "out"
            run("ch04/run.py", "--out", str(out))
            self.assertIn("verified files=10", run("ch04/check.py", "--out", str(out)))
            self.assertIn("TR-104,10000,6000,4000", (out / "differences.csv").read_text())
            for original in (ROOT / "ch04/start").rglob("*"):
                if original.is_file():
                    relative = original.relative_to(ROOT / "ch04/start")
                    self.assertEqual(original.read_bytes(), (out / "source" / relative).read_bytes())

    def test_empty_difference_and_unmatched_order(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source"
            out = Path(directory) / "out"
            shutil.copytree(ROOT / "ch04/start", source)
            receipts = source / "receipts.csv"
            manifest_path = source / "manifest.json"
            manifest = json.loads(manifest_path.read_text())
            for new_status, difference, legs in (("settled", 0, 2), ("accepted", 10000, 0)):
                lines = receipts.read_text().splitlines()
                receipts.write_text(lines[0] + "\n" + "\n".join(
                    line.rsplit(",", 1)[0] + "," + new_status for line in lines[1:]) + "\n")
                manifest["files"]["receipts.csv"] = hashlib.sha256(receipts.read_bytes()).hexdigest()
                manifest_path.write_text(json.dumps(manifest))
                result = run("ch04/run.py", "--from", str(source), "--out", str(out))
                self.assertIn(f"settled_legs={legs}", result)
                self.assertIn(f"difference={difference}", result)
                report = (out / "differences.csv").read_text().splitlines()
                self.assertEqual(len(report), 1 if difference == 0 else 2)
                self.assertIn("verified files=10", run("ch04/check.py", "--out", str(out)))

    def test_sql_answers(self):
        rows = run("ch04/query.py", "--csv", "ch04/gauge.csv",
                   "--sql", "solutions/ch04/readings.sql")
        self.assertIn("east | 2 | 1 | 5", rows)
        self.assertIn("west | 1 | 1 | 8", rows)
        self.assertEqual(run("solutions/ch04/roster.py").splitlines(),
                         ["ON", "Ada 2 2", "Bo 1 0", "Cy 1 0", "WHERE", "Ada 2 2"])

    def test_reject_changed_source(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source"
            shutil.copytree(ROOT / "ch04/start", source)
            (source / "orders.csv").write_text("changed")
            with self.assertRaises(subprocess.CalledProcessError):
                run("ch04/run.py", "--from", str(source), "--out", str(Path(directory) / "out"))
