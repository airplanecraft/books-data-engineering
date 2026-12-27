"""Run a single named task on the fixed teaching copy.
Book: Chapter 18, section 18.1
Run: python ch18/manual.py capture
"""
import argparse
from engine import step
from files import HERE
from tasks import TASKS

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("task", choices=TASKS)
    args = p.parse_args()
    root = HERE / "work/manual"
    print("checkpoint=" + step(args.task, HERE / "start/upstream", root, root / "out"))
