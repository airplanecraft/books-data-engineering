"""Compare grading counts with the filter in two positions.
Book: Chapter 4, section 4.6
Run: python solutions/ch04/roster.py
"""
from pathlib import Path
import duckdb

DATA = Path(__file__).resolve().parents[2] / "ch04/practice"
with duckdb.connect() as database:
    for name in ("roster", "submissions"):
        database.read_csv(str(DATA / f"{name}.csv")).create_view(name)
    for placement in ("ON", "WHERE"):
        clause = "AND" if placement == "ON" else "WHERE"
        print(placement)
        result = database.execute(f"""
            SELECT r.student, count(*), count(s.task)
            FROM roster AS r LEFT JOIN submissions AS s
              ON r.student = s.student {clause} s.state = 'graded'
            GROUP BY r.student ORDER BY r.student
        """)
        for student, rows, tasks in result.fetchall():
            print(student, rows, tasks)
