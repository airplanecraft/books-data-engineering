"""Try to index two receipt rows that claim the same payment leg.
Book: Chapter 3, section 3.2
Run: python ch03/duplicate.py
"""
from tables import index_rows

receipts = [
    {"order_id": "TR-104", "leg": "A", "amount_cents": 6000},
    {"order_id": "TR-104", "leg": "A", "amount_cents": 6100},
]

try:
    index_rows(receipts, ("order_id", "leg"))
except ValueError as error:
    print(error)
