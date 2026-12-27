"""Diagnose a wrong-width deployment through its ordinary scoring function.
Book: Chapter 22, section 22.5
Run: python solutions/ch22/width.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"ch22"))
from search import similarity

row = dict(encoder="desk-3c", vector=[2, 0, 0])
for vector in ([1, 0], [1, 0, 0]):
    try:
        print(vector, similarity(row, "desk-3c", vector))
    except ValueError as error:
        print(vector, str(error))
