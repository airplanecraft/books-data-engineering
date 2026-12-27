"""Show both rounds on the desk's event register.
Book: Chapter 12, section 12.1
Run: python ch12/inspect_events.py
"""
from files import HERE, read


def display():
    for row in read(HERE/"start/supplement/events.json"):
        print(row["event_id"], row["at"][11:16], row["notice"], row["version"],
              row["item"], row["event"], sep=" | ")


if __name__ == "__main__":
    display()
