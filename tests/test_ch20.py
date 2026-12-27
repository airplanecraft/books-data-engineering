"""Exercise both routes in an isolated companion copy.
Book: Chapter 20, section 20.1
Run: python -m unittest discover -s tests -p test_ch20.py
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class Monitoring(unittest.TestCase):
    def test_cost_and_refusal(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(__file__).resolve().parents[1] / "ch20"
            dest = Path(tmp) / "ch20"
            shutil.copytree(src, dest, ignore=shutil.ignore_patterns("out", "work", "__pycache__"))
            def run(name, *args, check=True):
                return subprocess.run([sys.executable, str(dest/name), *args],
                                      capture_output=True, text=True, check=check)
            run("run.py", "--copies", "2")
            run("check.py")
            lines = run("capacity.py", "--volume-bytes", "23", "--deadline-ms", "25").stdout
            self.assertEqual(lines.count("decision=hold"), 2)
            metrics = json.loads((dest/"work/measurements.json").read_text())
            self.assertEqual(metrics["incremental"]["written_bytes"], 2)
            self.assertEqual(metrics["full"]["read_bytes"], 12)
            receipt = dest/"start/upstream/manifest.json"
            contents = json.loads(receipt.read_text())
            del contents["files"]["exports/r2/train.jsonl"]
            receipt.write_text(json.dumps(contents))
            self.assertNotEqual(run("run.py", check=False).returncode, 0)

    def test_solutions(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            for name in ("ch20", "solutions/ch20"):
                shutil.copytree(root/name, work/name, ignore=shutil.ignore_patterns("out", "work"))
            for script, expected in (("solutions/ch20/coverage.py", "True 900 ['stale coverage']"),
                                     ("solutions/ch20/double.py", "incremental required=26 bytes")):
                output = subprocess.check_output([sys.executable, work/script], text=True)
                self.assertIn(expected, output)
