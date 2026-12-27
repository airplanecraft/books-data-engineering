"""Screen reviewed customer examples against frozen evaluation material.
Book: Chapter 17, section 17.2
Run: python ch17/run.py
"""
import re
import unicodedata
from datetime import datetime
from files import digest


def instant(value):
    parsed = datetime.fromisoformat(value)
    if parsed.utcoffset() is None:
        raise ValueError("timestamp needs an offset")
    return parsed


# region: overlap
def tokens(text):
    return set(re.findall(r"\w+", unicodedata.normalize("NFKC", text).casefold()))


def overlap(left, right):
    a, b = tokens(left), tokens(right)
    return len(a & b) / len(a | b) if a | b else 0.0
# endregion


def compared(row, reference):
    return max(overlap(row[field], reference[field]) for field in ("prompt", "completion"))


def stamp(row):
    return digest((row["prompt"] + "\x00" + row["completion"]).encode())


def reason(row, grant, clock, frozen, references, decisions):
    if (row["role"] != "customer" or grant["purpose"] != "supervised-training"
            or not grant["granted_at"] or instant(grant["granted_at"]) > clock
            or grant["revoked_at"] and instant(grant["revoked_at"]) <= clock):
        return "permission"
    if not row["reviewed_at"] or instant(row["reviewed_at"]) > clock:
        return "unreviewed"
    if any(not tokens(row[key]) for key in ("prompt", "completion")):
        return "empty text"
    if row["group_key"] in frozen:
        return "holdout group"
    for ref in references:
        decision = decisions.get((stamp(row), stamp(ref)))
        if decision == "duplicate":
            return "reviewed duplicate"
        if all(tokens(row[k]) == tokens(ref[k]) for k in ("prompt", "completion")):
            return "matching text"
        if compared(row, ref) >= 0.60 and decision != "distinct":
            return "unresolved overlap"
    return None
