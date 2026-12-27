"""Check released files independently.
Book: Chapter 19, section 19.3
Run: python ch19/check.py
"""
from pathlib import Path
import duckdb
from intake import NAMES, digest, read

HOME = Path(__file__).resolve().parent


def check(root, work):
    receipt = read(root / "manifest.json")
    expected = {"baseline.json","changes.json","run.json","permissions.json","release-log.json","initial.sql"}
    for label in ("r1", "r2"):
        expected.add(f"controlled/{label}.json")
        for name in NAMES:
            expected.add(f"exports/{label}/{name}." + ("jsonl" if name == "train" else "json"))
    assert receipt["batch"] == "desk-104" and receipt["version"] == "ch19-v1"
    assert expected == set(receipt["files"]) == set(receipt["rows"])
    for key in expected:
        path = root / key
        assert digest(path) == receipt["files"][key], key
        value = read(path) if path.suffix != ".sql" else {}
        assert receipt["rows"][key] == (len(value) if isinstance(value, list) else 1)
    rows = read(root / "baseline.json")
    with duckdb.connect() as db:
        db.execute((root / "initial.sql").read_text())
        assert sorted(db.execute("SELECT * FROM baseline").fetchall()) == sorted((r["key"], r["rows"]) for r in rows)
    p2 = read(root / "permissions.json")
    lookup = {}
    for label in ("r1", "r2"):
        path = root / f"exports/{label}/train.jsonl"
        mapping = read(root / f"controlled/{label}.json")
        assert mapping["version"] == "train-" + digest(path) and mapping["train_sha256"] == digest(path)
        for i, (row, link) in enumerate(zip(read(path), mapping["rows"], strict=True), 1):
            assert link["line"] == i and set(row) == {"prompt","completion"}
            pair = (row, link["group_key"])
            if label == "r1":
                lookup[link["turn_id"]] = pair
            else:
                assert lookup[link["turn_id"]] == pair
                assert not p2["groups"][link["group_key"]]["revoked_at"]
    log = read(root / "release-log.json")
    assert log["held_reader"] == log["after_rollback"] == [0]*4
    with duckdb.connect(str(work / "release.duckdb"), read_only=True) as db:
        assert db.execute("SELECT release FROM active").fetchone() == ("r2",)
        import json
        for name in NAMES:
            vals = db.execute(f"SELECT release,payload FROM {name} ORDER BY position").fetchall()
            assert all(version == "r2" for version, _ in vals)
            ext = "jsonl" if name == "train" else "json"
            assert [json.loads(raw) for _, raw in vals] == read(root / f"exports/r2/{name}.{ext}")
    print("PASS receipts, initial database, current release and controlled line mapping")


if __name__ == "__main__":
    check(HOME / "out", HOME / "work")
