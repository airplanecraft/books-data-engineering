"""Check retries, immutable revisions, late arrivals, and the handoff.
Book: Chapter 9, section 9.4
Run: python -m unittest discover -s tests -p test_ch09.py
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class MergeTests(unittest.TestCase):
    def command(self, *args, check=True):
        return subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True,
                              text=True, check=check)

    def test_handoff(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            self.command("ch09/run.py", "--out", str(out))
            first = (out / "manifest.json").read_bytes()
            self.command("ch09/run.py", "--out", str(out))
            self.assertEqual(first, (out / "manifest.json").read_bytes())
            self.command("ch09/check.py", "--out", str(out))
            rows = json.loads((out / "current.json").read_text())
            self.assertEqual([(r["rev"], r["status"]) for r in rows],
                             [(2, "deleted"), (1, "settled"), (2, "settled")])
            (out / "history.json").unlink()
            self.assertNotEqual(self.command("ch09/check.py", "--out", str(out),
                                             check=False).returncode, 0)

    def test_conflicting_old_revision(self):
        result = self.command("ch09/practice.py", "ch09/practice/conflict.json", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("STOP before delivery 4: revision conflict", result.stderr)

    def test_reference_note(self):
        result = self.command("solutions/ch09/conflict.py")
        self.assertIn("last safe delivery: 3", result.stdout)
        self.assertIn("sub-1 active sub-4 paused", result.stdout)

    def test_resubscription(self):
        result = self.command("ch09/practice.py", "solutions/ch09/resume.json")
        self.assertIn("5 sub-2 -> rev 3 active", result.stdout)
