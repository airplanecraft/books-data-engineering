"""Recompute the case package and check every held-out reference path.
Book: Chapter 16, section 16.4
Run: python ch16/check.py
"""
import argparse
from pathlib import Path

from files import HERE, OUT, read, verify
from run import build


def check(out, parent, policy):
    verify(out,OUT,"ch16-v1","ch15+policy")
    expected = build(parent,policy)
    for name, value in expected.items():
        if read(out/(name+".json")) != value:
            raise ValueError("case package differs: " + name)
    for row in expected["checks"]:
        if row["reasons"]:
            raise ValueError("reference path failed: " + row["case_id"])
    print(f"verified paths={len(expected['checks'])} limited_cases={expected['coverage']['limitations']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,default=HERE/"out")
    parser.add_argument("--from",dest="parent",type=Path,default=HERE/"start/ch15")
    parser.add_argument("--policy",type=Path,default=HERE/"start/supplement")
    args = parser.parse_args()
    check(args.out,args.parent,args.policy)
