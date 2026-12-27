"""Read invoice lines without changing the source.
Book: Chapter 3, section 3.2
Run: python ch03/read_lines.py
"""
# region: lines
import csv

path = "ch03/start/supplement/invoice_lines.csv"
with open(path, encoding="utf-8", newline="") as source:
    rows = list(csv.DictReader(source))
print(rows[0])
# endregion
