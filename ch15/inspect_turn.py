"""Print a read-only tool record and the separate human reply.
Book: Chapter 15, section 15.1
Run: python ch15/inspect_turn.py
"""
import argparse
from pathlib import Path

from files import HERE, read


def inspect(out, turn):
    rows = [r for r in read(out/"events.json") if r["turn_id"] == turn]
    if len(rows) != 3:
        raise ValueError("expected three recorded events")
    question, tool, reply = [r["body"] for r in rows]
    print(question)
    print(tool["requested_at"], tool["operation"], tool["request"])
    print(tool["returned_at"], tool["result"], tool["error"])
    print("desk:", reply)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE/"out")
    parser.add_argument("--turn", default="T104.1")
    args = parser.parse_args()
    inspect(args.out,args.turn)
