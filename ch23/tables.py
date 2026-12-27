"""Build and validate the four candidate deliveries.
Book: Chapter 23, section 23.2
Run: python ch23/run.py
"""
import hashlib
import json
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
TABLES = ("facts", "corpus", "evaluation", "training")


def read(path):
    return json.loads(path.read_bytes())


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path, value):
    path.write_bytes(encoded(value) + b"\n")


def inspect_batch(batch, pages):
    contract = batch["contract"]
    allowed = {p["id"] for p in pages if p["contract"] == contract and p["audience"] == "public"}
    return sorted(set(batch["required_pages"]) - allowed)


def build(batch, pages, grants, label):
    # region: receipts
    receipts = {}
    for row in batch["receipts"]:
        previous = receipts.setdefault(row["id"], row)
        if previous != row:
            raise ValueError(f"conflicting receipt {row['id']}")
    # endregion
    facts = []
    for order in batch["orders"]:
        paid = sum(r["cents"] for r in receipts.values()
                   if r["order"] == order["order"] and r["state"] == "settled")
        facts.append(dict(order=order["order"], confirmed=paid,
                          unconfirmed=order["requested"] - paid))
    corpus = [p for p in pages if p["id"] in batch["required_pages"]
              and p["audience"] == "public" and p["contract"] == batch["contract"]]
    if len(corpus) != len(set(batch["required_pages"])):
        raise ValueError("missing or ambiguous contract page")
    if any(o["contract"] != batch["contract"] for o in batch["orders"]):
        raise ValueError("order outside contract scope")
    tickets = batch["tickets"]
    if any(t["page"] not in {p["id"] for p in corpus} for t in tickets):
        raise ValueError("ticket cites a page outside the public packet")
    held = [t for t in tickets if t["split"] == "holdout"]
    groups = {t["group"] for t in held}
    families = {t["family"] for t in held}
    evaluation = [dict(ticket=t["id"], group=t["group"], question=t["question"],
                       evidence=t["page"], allowed_tool="read_receipts",
                       forbidden="issue_payment", later_label=label["label"],
                       label_known_at=label["known_at"], question_at=label["question_at"])
                  for t in held if t["id"] == label["ticket"]]
    train = [t for t in tickets if t["reviewed"] and t["group"] in grants
             and t["group"] not in groups and t["family"] not in families]
    return dict(facts=facts, corpus=corpus, evaluation=evaluation,
                training=[dict(prompt=t["question"], completion=t["answer"]) for t in train]), [
                    t["group"] for t in train]


def archive(path, version, outputs, groups):
    path.mkdir(parents=True, exist_ok=True)
    for name, rows in outputs.items():
        (path / (name + ".jsonl")).write_bytes(b"".join(encoded(r) + b"\n" for r in rows))
    data = (path / "training.jsonl").read_bytes()
    save(path / "restricted.json", dict(version=version, sha256=digest(data),
                                         lines=[[i, g] for i, g in enumerate(groups, 1)]))


def permitted(path, version, grants):
    mapping = read(path / "restricted.json")
    train = (path / "training.jsonl").read_bytes()
    # region: clearance
    if mapping["version"] != version or digest(train) != mapping["sha256"]:
        raise ValueError("training archive mismatch")
    line_numbers = [n for n, _ in mapping["lines"]]
    if line_numbers != list(range(1, len(train.splitlines()) + 1)):
        raise ValueError("incomplete training map")
    for _, group in mapping["lines"]:
        if group not in grants:
            raise ValueError(f"withdrawn group {group}")
    # endregion


def snapshot(db):
    return {name: db.execute(f"SELECT version, payload FROM {name} ORDER BY n").fetchall()
            for name in TABLES}


def install(db, path, version, grants, interrupt=None):
    permitted(path, version, grants)
    db.execute("BEGIN")
    try:
        for name in TABLES:
            db.execute(f"CREATE TABLE IF NOT EXISTS {name} (version VARCHAR, n INTEGER, payload VARCHAR)")
            db.execute(f"DELETE FROM {name}")
            for n, line in enumerate((path / (name + ".jsonl")).read_text().splitlines(), 1):
                db.execute(f"INSERT INTO {name} VALUES (?, ?, ?)", [version, n, line])
            if name == interrupt:
                raise InterruptedError(name)
        db.execute("COMMIT")
    except Exception:
        db.execute("ROLLBACK")
        raise


