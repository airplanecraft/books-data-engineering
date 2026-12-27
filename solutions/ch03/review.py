"""Remove one mapping in a copy and inspect the outstanding role.
Book: Chapter 3, section 3.4
Run: python solutions/ch03/review.py
"""
import csv
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

chapter = Path(__file__).resolve().parents[2] / "ch03"
with TemporaryDirectory() as temporary:
    folder = Path(temporary)
    mapping = folder / "map.csv"
    with (chapter / "start/supplement/customer_map.csv").open() as source, mapping.open("w") as target:
        reader = csv.DictReader(source)
        writer = csv.DictWriter(target, reader.fieldnames)
        writer.writeheader()
        writer.writerows(row for row in reader if row["source"] != "sales")
    subprocess.run([sys.executable, str(chapter / "run.py"), "--mapping", str(mapping),
                    "--out", str(folder / "out")], check=True)
