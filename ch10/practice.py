"""Issue a separate practice supplement after a desk colleague changes teams.
Book: Chapter 10, section 10.4
Run: python ch10/practice.py --dest ch10/work/transfer
"""
import argparse
import shutil
from pathlib import Path
from files import HERE, descriptor, read, write, verify
from run import SUP


def issue(dest):
    original = HERE/"start/supplement"
    if dest.resolve().is_relative_to((HERE/"start").resolve()):
        raise ValueError("choose a separate practice directory")
    verify(original, SUP, "ch10-sample-v1", "supplement")
    shutil.copytree(original, dest)
    access = read(dest/"access.json")
    for grant in access["grants"]:
        if grant["purpose"] == "case-work":
            grant["withdrawn"] = access["clock"]
    copies = read(dest/"copies.json")
    copies.append(dict(copy="former-agent-cache", purpose="case-work",
                       retain_until="2026-11-07T00:00:00Z", confirmed_at=None))
    write(dest/"access.json", access)
    write(dest/"copies.json", copies)
    write(dest/"manifest.json", descriptor(dest, SUP, "ch10-sample-v1", "supplement"))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--dest", type=Path, required=True)
    issue(p.parse_args().dest)
