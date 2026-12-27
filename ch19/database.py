"""Replace the four delivery tables together.
Book: Chapter 19, section 19.3
Run: python ch19/run.py
"""
import json
import duckdb
from intake import NAMES


def initial(baseline):
    lines = ["CREATE TABLE baseline(key VARCHAR, rows INTEGER);"]
    for row in baseline:
        key = row["key"].replace("'", "''")
        lines.append(f"INSERT INTO baseline VALUES ('{key}', {int(row['rows'])});")
    for name in NAMES:
        lines.append(f"CREATE TABLE {name}(release VARCHAR, position INTEGER, payload VARCHAR);")
    lines.append("CREATE TABLE active(release VARCHAR);")
    lines.append("INSERT INTO active VALUES ('r0');")
    return "\n".join(lines) + "\n"


# region: switch
def replace(conn, label, data, fail_after=None):
    conn.execute("BEGIN")
    try:
        for n, name in enumerate(NAMES, 1):
            conn.execute(f"DELETE FROM {name}")
            for i, row in enumerate(data[name], 1):
                values = [label, i, json.dumps(row)]
                conn.execute(f"INSERT INTO {name} VALUES (?, ?, ?)", values)
            if n == fail_after:
                raise RuntimeError(f"interrupted after {name}")
        conn.execute("UPDATE active SET release=?", [label])
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise

# endregion

def snapshot(conn):
    return [conn.execute(f"SELECT count(*) FROM {name}").fetchone()[0] for name in NAMES]


def demonstrate(path, sql, data, revised, fail_after=1):
    with duckdb.connect(str(path)) as writer, duckdb.connect(str(path)) as reader:
        writer.execute(sql)
        try:
            replace(writer, "r1", data, fail_after)
        except RuntimeError as exc:
            interruption = str(exc)
        reader.execute("BEGIN")
        rolled_back = snapshot(reader)
        reader.execute("COMMIT")
        reader.execute("BEGIN")
        first = reader.execute("SELECT count(*) FROM facts").fetchone()[0]
        replace(writer, "r1", data)
        held = [first] + [reader.execute(f"SELECT count(*) FROM {name}").fetchone()[0]
                          for name in NAMES[1:]]
        reader.execute("COMMIT")
        reader.execute("BEGIN")
        fresh = snapshot(reader)
        reader.execute("COMMIT")
        if rolled_back != held or any(held) or fresh != [len(data[k]) for k in NAMES]:
            raise ValueError("inconsistent reader snapshot")
        replace(writer, "r2", revised)
    return {"failure": interruption, "after_rollback": rolled_back, "held_reader": held,
            "fresh_reader": fresh, "active": "r2"}
