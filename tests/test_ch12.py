"""Exercise the published package and changed school evidence.
Book: Chapter 12, section 12.6
Run: python -m unittest discover -s tests -p test_ch12.py
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def run(*args, ok=True):
    return subprocess.run([sys.executable, *map(str,args)], cwd=ROOT, capture_output=True,
                          text=True, check=ok)


class ClaimTests(unittest.TestCase):
    def test_package(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)/"out"
            run("ch12/run.py","--out",out)
            run("ch12/run.py","--out",out)
            run("ch12/check.py","--out",out)
            facts = json.loads((out/"facts.json").read_text())
            expected = json.loads((ROOT/"ch12/start/upstream/answers.json").read_text())
            self.assertEqual([dict(kind="business_answer", **q) for q in expected], facts[:len(expected)])
            self.assertEqual([(r["item"],r["status"]) for r in facts[len(expected):]],
                             [("photo","requested"),("estimate","received"),("statement","uploaded")])
            (out/"facts.json").write_text("[]")
            self.assertNotEqual(run("ch12/check.py","--out",out,ok=False).returncode,0)

    def test_school(self):
        self.assertIn("1 | map | approved",run("ch12/school.py","--time","08:30").stdout)
        reference = (ROOT/"solutions/ch12/rounds.md").read_text()
        self.assertIn("round 2 map requested", reference)
        args = ("ch12/school.py","--file","solutions/ch12/late.json")
        self.assertIn("2 | form | received",run(*args).stdout)
        self.assertIn("2 | form | approved",run(*args,"--time","10:15").stdout)
