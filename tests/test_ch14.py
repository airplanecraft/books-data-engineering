"""Replay the retrieval package and challenge its permission and timing boundaries.
Book: Chapter 14, section 14.4
Run: python -m unittest discover -s tests -p test_ch14.py
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class RetrievalTests(unittest.TestCase):
    def run_script(self, script, *args, check=True):
        return subprocess.run([sys.executable, script, *args], cwd=ROOT, text=True,
                              capture_output=True, check=check)

    def test_package_and_damage(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)/"out"
            self.run_script("ch14/run.py", "--out", out)
            self.run_script("ch14/check.py", "--out", out)
            r = json.loads((out/"metrics.json").read_text())
            self.assertEqual((r["hybrid_hits"], r["lexical_hits"], r["refusals"]), (4, 3, 3))
            (out/"queries.json").write_text("[]")
            self.assertNotEqual(self.run_script("ch14/check.py", "--out", out, check=False).returncode, 0)

    def test_refusals_and_transfer(self):
        for query, reason in [("internal-denied", "no authorized evidence"),
                              ("contract-conflict", "conflicting contract"),
                              ("premium-then", "no matching eligible source")]:
            self.assertIn("REFUSE | " + reason, self.run_script("ch14/inspect_query.py", query).stdout)
        self.assertIn("[] no matching eligible source", self.run_script("solutions/ch14/withdrawal.py").stdout)
        lines = self.run_script("solutions/ch14/library.py").stdout.splitlines()
        self.assertIn("no matching eligible source", lines[0])
        self.assertIn("library-rule/v2", lines[1])
