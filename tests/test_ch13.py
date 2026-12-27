"""Exercise document selection, withdrawal and source location.
Book: Chapter 13, section 13.6
Run: python -m unittest discover -s tests -p test_ch13.py
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args, check=True):
    return subprocess.run([sys.executable, *map(str, args)], cwd=ROOT, text=True,
                          capture_output=True, check=check)


class DocumentsTest(unittest.TestCase):
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)/"out"
            run("ch13/run.py", "--out", dest)
            run("ch13/check.py", "--out", dest)
            parents = {(x["doc_id"], x["version"]): x for x in json.loads((dest/"sources.json").read_text())}
            self.assertNotIn(("legacy-contact", 1), parents)
            for row in json.loads((dest/"chunks.json").read_text()):
                parent = parents[row["doc_id"], row["version"]]
                self.assertEqual(parent["text"][row["start"]:row["end"]], row["text"])
                if row["kind"] == "internal":
                    self.assertNotIn("customer", row["roles"])
            queries = {q["query_id"]: q for q in json.loads((dest/"queries.json").read_text())}
            self.assertIsNone(queries["motor-conflict"]["contract_key"])
            upstream = Path(tmp)/"up"
            shutil.copytree(ROOT/"ch13/start/upstream", upstream)
            (upstream/"revisions.json").unlink()
            self.assertNotEqual(run("ch13/run.py", "--from", upstream, "--out", dest, check=False).returncode, 0)

    def test_exercises(self):
        self.assertIn("[9,18) Keep the ", run("solutions/ch13/notice.py").stdout)
        self.assertIn("archive []", run("solutions/ch13/retention.py").stdout)
