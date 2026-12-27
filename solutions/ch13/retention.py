"""Withdraw a formerly public FAQ version and rebuild a disposable package.
Book: Chapter 13, section 13.6
Run: python solutions/ch13/retention.py
"""
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"ch13"))
from files import HERE, SUP, manifest, read, write
from run import build
from check import check

with TemporaryDirectory() as tmp:
    extra, output = Path(tmp)/"extra", Path(tmp)/"out"
    shutil.copytree(HERE/"start/supplement", extra)
    withdrawn = read(extra/"withdrawals.json")
    withdrawn.append(dict(doc_id="refund-faq", version=1))
    write(extra/"withdrawals.json", withdrawn)
    write(extra/"manifest.json", manifest(extra, SUP, "ch13-sample-v1", "supplement"))
    build(HERE/"start/upstream", extra, output)
    check(output)
    for name in ("sources", "archive", "chunks"):
        rows = read(output/f"{name}.json")
        print(name, [(r["doc_id"], r["version"]) for r in rows if r["doc_id"] == "refund-faq"])
