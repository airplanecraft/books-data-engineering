"""Exercise training exports through their public commands.
Book: Chapter 17, section 17.4
Run: python -m unittest discover -s tests -p test_ch17.py
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]


class TrainingTest(unittest.TestCase):
    def invoke(self, script, *args, ok=True):
        result = subprocess.run([sys.executable, str(CODE / "ch17" / script), *args],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return result.stdout

    def test_withdrawal_and_integrity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            before, after, policy = [root / n for n in ("before", "after", "policy")]
            self.invoke("run.py", "--out", before)
            self.invoke("check.py", "--out", before)
            self.invoke("withdraw.py", "F503.1", "--to", policy)
            self.invoke("run.py", "--supplement", policy, "--out", after)
            self.invoke("check.py", "--out", after)
            old = (before / "train.jsonl").read_bytes().splitlines()
            new = (after / "train.jsonl").read_bytes().splitlines()
            self.assertEqual(len(old), 2)
            self.assertEqual(old[1:], new)
            self.assertEqual(set(json.loads(new[0])), {"prompt", "completion"})
            links = json.loads((after / "lineage.json").read_text())["rows"]
            self.assertEqual([(r["line"], r["turn_id"]) for r in links], [(1, "F505.1")])
            (after / "train.jsonl").write_bytes(b"")
            self.invoke("check.py", "--out", after, ok=False)

    def test_missing_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp) / "source"
            shutil.copytree(CODE / "ch17/start/ch16", parent)
            (parent / "comparison.json").unlink()
            self.invoke("run.py", "--from", parent, "--out", Path(tmp) / "output", ok=False)

    def test_solutions(self):
        for path, expected in [("solutions/ch17/boundary.py", "0.50 flag at .60: False"),
                               ("solutions/ch17/withdrawal.py", "remaining: F503.1")]:
            output = subprocess.check_output([sys.executable, CODE / path], text=True)
            self.assertIn(expected, output)
