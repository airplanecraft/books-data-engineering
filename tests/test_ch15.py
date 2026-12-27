"""Exercise both package inputs and the late-receipt boundary.
Book: Chapter 15, section 15.4
Run: python -m unittest discover -s tests -p test_ch15.py
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

BASE = Path(__file__).resolve().parents[1]/"ch15"


class ConversationTests(unittest.TestCase):
    def test_packages(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)/"out"
            subprocess.run([sys.executable,BASE/"run.py","--out",out],check=True)
            subprocess.run([sys.executable,BASE/"check.py","--out",out],check=True)
            rows = {r["turn_id"]:r for r in json.loads((out/"features.json").read_text())}
            self.assertEqual(rows["T104.1"]["tool"]["result"]["settled_cents"],6000)
            self.assertEqual(rows["T104.2"]["tool"]["result"]["settled_cents"],10000)
            self.assertEqual(rows["T104.1"]["history"],[])
            self.assertFalse(rows["X401.1"]["tool"]["evidence_ids"])
            cards = {r["turn_id"]:r for r in json.loads((out/"cards.json").read_text())}
            self.assertNotIn("handoff", cards["T104.1"])
            self.assertEqual(cards["M301.1"]["handoff"]["status"], "draft")
            self.assertEqual(cards["M301.1"]["handoff"]["ticket_id"], "M301")
            reviews = {r["turn_id"]:r for r in json.loads((out/"review.json").read_text())}
            self.assertFalse(reviews["F506.1"]["mature"])
            self.assertIsNone(reviews["F506.1"]["reference"])
            for chapter in ("ch12","ch14"):
                start = Path(tmp)/chapter
                shutil.copytree(BASE/"start"/chapter,start)
                next(start.glob("lineage.json")).write_text("{}")
                inputs = [start if c==chapter else BASE/"start"/c for c in ("ch12","ch14")]
                run = subprocess.run([sys.executable,BASE/"run.py","--from",*inputs,"--out",out],
                                     capture_output=True)
                self.assertNotEqual(run.returncode,0)

    def test_parcel(self):
        root = BASE.parent
        source = (root/"solutions/ch15/parcel.md").read_text()
        self.assertIn("unsupported",source)
        original = subprocess.check_output([sys.executable,BASE/"parcel.py"],text=True)
        changed = subprocess.check_output([sys.executable,BASE/"parcel.py","--file",
                                          root/"solutions/ch15/early.json"],text=True)
        self.assertEqual(original.splitlines(),["10:00 in transit","10:20 delivered"])
        self.assertEqual(changed.splitlines(),["10:00 delivered","10:20 delivered"])
