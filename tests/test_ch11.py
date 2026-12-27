"""Replay chapter eleven with isolated output and compare both entry points.
Book: Chapter 11, section 11.4
Run: python -m unittest discover -s tests -p test_ch11.py
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parents[1]/"ch11"


class AsOfTest(unittest.TestCase):
    def test_replay(self):
        with TemporaryDirectory() as temp:
            out = Path(temp)/"out"
            args = [sys.executable, str(HERE/"run.py"), "--out", str(out)]
            subprocess.run(args, check=True, capture_output=True)
            subprocess.run(args + ["--from", str(HERE/"start/upstream")], check=True, capture_output=True)
            subprocess.run([sys.executable, str(HERE/"check.py"), "--out", str(out)], check=True, capture_output=True)
            rows = {r["query_id"]:r for r in json.loads((out/"answers.json").read_text())}
            self.assertEqual([rows[k]["settled_cents"] for k in ("refund-then", "refund-now")], [6000,10000])
            self.assertEqual(rows["refund-then"]["paid_cents"], 10000)
            self.assertEqual(rows["home-now"]["renewal_status"], "offered")
            self.assertEqual(rows["home-now"]["premium_cents"], 79000)
            self.assertIsNone(rows["motor-conflict"]["contract_key"])
            self.assertEqual(rows["unknown"]["reason"], "missing contract")
            bad = Path(temp)/"source"
            shutil.copytree(HERE/"start/upstream", bad)
            (bad/"asof.json").unlink()
            self.assertNotEqual(subprocess.run(args + ["--from", str(bad)], capture_output=True).returncode, 0)

    def test_solutions(self):
        for file, expected in [
            ("solutions/ch11/replay.py", "10:04:00 P-H201/HOME-2/r2 79000 offered"),
            ("solutions/ch11/library.py", "conflicting contract"),
        ]:
            result = subprocess.check_output([sys.executable, file], cwd=HERE.parent, text=True)
            self.assertIn(expected, result)
