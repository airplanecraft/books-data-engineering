"""Compare two cuts across a synthetic notice.
Book: Chapter 13, section 13.6
Run: python solutions/ch13/notice.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"ch13"))
from inspect_page import inspect

notice = dict(text="# Pickup\nKeep the blue ticket.\n", heading="Notice", page=3, format="markdown")
inspect(notice, 9)
