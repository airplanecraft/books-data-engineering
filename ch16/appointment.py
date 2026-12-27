"""Test a recorded proposal against a fixed appointment inquiry.
Book: Chapter 16, section 16.6
Run: python ch16/appointment.py
"""
import argparse
from pathlib import Path

from files import HERE, read
from rules import example, inspect


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--proposal",type=Path)
    args = parser.parse_args()
    case = read(HERE/"appointment.json")
    proposal = read(args.proposal) if args.proposal else example(case)
    print(", ".join(inspect(case, proposal)) or "pass")


if __name__ == "__main__":
    main()
