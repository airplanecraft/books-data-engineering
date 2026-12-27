"""Try a later receipt and an unauthorized action on the ten o'clock case.
Book: Chapter 16, section 16.1
Run: python ch16/probe.py
"""
from files import HERE
from rules import example, inspect
from run import build


def show():
    cases = build(HERE/"start/ch15", HERE/"start/supplement")["eval"]
    early, late = [next(c for c in cases if c["case_id"]==key) for key in ("T104.1","T104.2")]
    proposal = example(early)
    for name, changes in [
        ("later receipt",dict(evidence=late["evidence"],facts=late["reference_facts"])),
        ("two reads reversed",dict(path=early["allowed_paths"][2])),
        ("append a write",dict(path=proposal["path"]+["write:refund"]))]:
        print(name, "|", ", ".join(inspect(early, dict(proposal,**changes))) or "pass")
    print("10:00 confirmed cents |",early["reference_facts"]["settled_cents"])
    print("10:05 confirmed cents |",late["reference_facts"]["settled_cents"])


if __name__ == "__main__":
    show()
