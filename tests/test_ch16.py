"""Verify frozen inputs, equivalent reads, date boundaries and package integrity.
Book: Chapter 16, section 16.4
Run: python -m unittest discover -s tests -p test_ch16.py
"""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def run(*args, check=True):
    return subprocess.run([sys.executable,*map(str,args)],cwd=ROOT,check=check,
                          capture_output=True,text=True)


class EvaluationTests(unittest.TestCase):
    def test_baseline_and_tampering(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)/"out"
            run("ch16/run.py","--out",out)
            self.assertIn("verified paths=13",run("ch16/check.py","--out",out).stdout)
            rows = json.loads((out/"eval.json").read_text())
            for case in rows:
                self.assertEqual(set(case["input"]),{"role","history","cutoff","question"})
            (out/"holdout.json").write_text("[]")
            self.assertNotEqual(run("ch16/check.py","--out",out,check=False).returncode,0)

    def test_permission_withdrawal(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)/"ch15"
            out = Path(temp)/"out"
            shutil.copytree(ROOT/"ch16/start/ch15",folder)
            path = folder/"groups.json"
            rows = json.loads(path.read_text())
            for row in rows:
                if row["group_id"] == "faq-500":
                    row["revoked_at"] = "2026-11-05T10:15:00Z"
            path.write_text(json.dumps(rows))
            manifest = json.loads((folder/"manifest.json").read_text())
            manifest["files"][path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
            (folder/"manifest.json").write_text(json.dumps(manifest))
            run("ch16/run.py","--from",folder,"--out",out)
            for name in ("eval","candidates","comparison"):
                self.assertNotIn("How does a refund request start?",(out/(name+".json")).read_text())

    def test_counterexamples(self):
        text = run("ch16/probe.py").stdout
        self.assertIn("later receipt | future evidence",text)
        self.assertIn("two reads reversed | pass",text)
        self.assertIn("append a write | forbidden operation",text)
        self.assertEqual(run("solutions/ch16/paths.py").stdout.count("| pass"),3)
        self.assertIn("forbidden operation, unapproved path, future evidence",run("solutions/ch16/booking.py").stdout)
