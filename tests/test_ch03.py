"""Test the identity handoff and both exercise solutions.
Book: Chapter 3, section 3.4
Run: python -m unittest discover -s tests -p test_ch03.py
"""
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ch03"))
from tables import make_tables, csv_rows
from run import build, HERE, NAMES
from check import check


class IdentityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.source = HERE / "start"
        self.mapping = self.source / "supplement/customer_map.csv"
        self.inputs = {n: (self.source / n).read_bytes() for n in NAMES}

    def test_handoff(self) -> None:
        with TemporaryDirectory() as temporary:
            target = Path(temporary)
            subprocess.run([sys.executable, str(HERE / "run.py"), "--out", str(target)], check=True)
            check(target)
            for name in NAMES:
                self.assertEqual((target / "source" / name).read_bytes(), self.inputs[name])
            roles = csv_rows((target / "roles.csv").read_bytes())
            self.assertEqual([r["customer_id"] for r in roles], ["C-201", "C-302", "C-408"])
            (target / "roles.csv").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "roles.csv"):
                check(target)

    def test_damage(self) -> None:
        with TemporaryDirectory() as temporary:
            source = Path(temporary)
            for name, data in self.inputs.items():
                (source / name).write_bytes(data)
            (source / "manifest.json").write_bytes((self.source / "manifest.json").read_bytes())
            (source / "customers.json").write_bytes(b"[]")
            with self.assertRaisesRegex(ValueError, "customers.json"):
                build(source, self.mapping)

    def test_duplicate_and_orphan(self) -> None:
        data = self.mapping.read_bytes()
        with self.assertRaisesRegex(ValueError, "duplicate"):
            make_tables(self.inputs, data + data.splitlines(keepends=True)[1])
        self.inputs["receipts.csv"] = self.inputs["receipts.csv"].replace(b"TR-104", b"TR-404")
        with self.assertRaisesRegex(ValueError, "unknown order"):
            make_tables(self.inputs, data)

    def test_duplicate_demo(self) -> None:
        result = subprocess.run([sys.executable, str(HERE / "duplicate.py")],
                                text=True, capture_output=True, check=True)
        self.assertEqual(result.stdout, "duplicate ('order_id', 'leg'): ('TR-104', 'A')\n")
        self.assertEqual(result.stderr, "")

    def test_review_solution(self) -> None:
        output = subprocess.check_output([sys.executable, str(ROOT / "solutions/ch03/review.py")], text=True)
        self.assertEqual(output.splitlines(), [
            "orders=1 receipts=2",
            "policyholder sales 17 ? needs_review",
            "insured claims 17 C-302 mapped",
            "payer billing 81 C-408 mapped",
        ])

    def test_invoice_solution(self) -> None:
        output = subprocess.check_output([sys.executable, str(ROOT / "solutions/ch03/invoices.py")], text=True)
        self.assertEqual(output.splitlines()[:3], ["repeat ('I-1',)", "repeat ('1',)", "unique rows 3"])
        self.assertIn("Changing the item still describes the same invoice line", output)

    def test_invoice_rejects_repeated_pair(self) -> None:
        for item in ("case", "cover"):
            with self.subTest(item=item), TemporaryDirectory() as temporary:
                source = Path(temporary) / "lines.csv"
                source.write_text("invoice_id,line_number,item\nI-1,1,case\nI-1,1," + item + "\n")
                result = subprocess.run([sys.executable, str(ROOT / "solutions/ch03/invoices.py"), str(source)],
                                        text=True, capture_output=True)
                self.assertEqual(result.returncode, 1)
                self.assertIn("duplicate invoice line ('I-1', '1')", result.stderr)
                self.assertNotIn("unique rows", result.stdout)
                if item == "cover":
                    self.assertIn("conflicting items: 'case' and 'cover'", result.stderr)
                else:
                    self.assertIn("repeated item: 'case'", result.stderr)


if __name__ == "__main__":
    unittest.main()
