"""Build a purpose-limited handoff from the verified desk batch.
Book: Chapter 10, section 10.1
Run: python ch10/run.py
"""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from files import HERE, descriptor, read, verify, write, upstream_names
from project import allowed, evidence, views

NAMES = {"asof.json", "operations.json", "lineage.json", "views.json", "copies.json"}
SUP = {"access.json", "aliases.json", "copies.json", "operations.json"}


def build(source, extra, out):
    for protected in (source, extra, HERE / "start"):
        if protected.resolve().is_relative_to(out.resolve()) or out.resolve().is_relative_to(protected.resolve()):
            raise ValueError("input and output overlap")
    verify(source, upstream_names(), "ch09-v1", "ch08")
    verify(extra, SUP, "ch10-sample-v1", "supplement")
    access = read(extra / "access.json")
    clock = access["clock"]
    grants = {g["purpose"]: g for g in access["grants"]}
    for purpose in ("dated-evidence", "daily-run"):
        if not allowed(grants[purpose], clock, purpose):
            raise ValueError("missing active permission for " + purpose)
    settings = dict(access, grants=[g for g in access["grants"] if g["role"] in {"agent", "customer", "quality"}])
    desk = views(source, settings, read(extra / "aliases.json"))
    daily = read(extra / "operations.json")
    daily["permissions"] = [g for g in access["grants"] if g["purpose"] == "daily-run"]
    copies = []
    for row in read(extra / "copies.json"):
        expired = clock >= row["retain_until"]
        revoked = not allowed(grants[row["purpose"]], clock, row["purpose"])
        status = "retain"
        if expired or revoked:
            status = "confirmed removed" if row["confirmed_at"] and row["confirmed_at"] <= clock else "unresolved"
        copies.append(dict(row, disposition=status))
    lineage = dict(run="desk-104/10/01", clock=clock, rule="ch10-v1", parent="desk-104/ch09-v1",
                   inputs=read(source/"manifest.json")["files"], supplement=read(extra/"manifest.json")["files"],
                   parents={"asof.json":["policies.json", "history.json", "facts.json", "accepted.json",
                          "notifications.json", "raw/ch06/events.json", "raw/ch06/supplement/snapshot.json",
                          "raw/ch06/source/orders.csv"],
                       "views.json":["raw/ch06/source/roles.csv", "supplement/access.json", "supplement/aliases.json"],
                       "copies.json":["supplement/access.json", "supplement/copies.json"],
                       "operations.json":["supplement/operations.json", "supplement/access.json"]},
                   outputs={"asof.json":"dated-evidence", "operations.json":"daily-run",
                            "views.json":"desk projections", "copies.json":"retention review"})
    data = {"asof.json": evidence(source), "views.json": desk, "operations.json": daily,
            "lineage.json": lineage, "copies.json": copies}
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp)/"new"
        stage.mkdir()
        for name, value in data.items():
            write(stage/name, value)
        manifest = descriptor(stage, NAMES, "ch10-v1", "ch09")
        write(stage/"manifest.json", manifest)
        if out.exists():
            verify(out, NAMES, "ch10-v1", "ch09")
            if read(out/"manifest.json") != manifest:
                raise ValueError("choose a new output for a changed run")
        else:
            stage.rename(out)
    print("views:", ", ".join(sorted(desk)))
    print("copy review:", ", ".join(r["copy"] + "=" + r["disposition"] for r in copies))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--from", dest="source", type=Path, default=HERE/"start/upstream")
    p.add_argument("--supplement", type=Path, default=HERE/"start/supplement")
    p.add_argument("--out", type=Path, default=HERE/"out")
    a = p.parse_args()
    build(a.source, a.supplement, a.out)
