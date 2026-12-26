import unittest
from decimal import Decimal

from analysis import analyze


class InvoiceTests(unittest.TestCase):
    invoice = dict(invoice="A", issued="2026-03-01", gross="5000", days="10", rate_pct="2")
    payment = dict(invoice="A", paid_on="2026-03-11", amount="4900")

    def status(self, *payments):
        return analyze([self.invoice], payments)[0]["status"]

    def test_deadline_inclusive(self):
        self.assertEqual(self.status(self.payment), "Captured")

    def test_late_full_payment(self):
        self.assertEqual(self.status(dict(self.payment, paid_on="2026-03-12", amount="5000")), "Missed")

    def test_missing(self):
        self.assertEqual(self.status(), "Review")

    def test_split(self):
        self.assertEqual(self.status(self.payment, self.payment), "Review")

    def test_partial(self):
        self.assertEqual(self.status(dict(self.payment, amount="100")), "Review")

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            analyze([self.invoice] * 2, [])

    def test_unknown(self):
        with self.assertRaises(ValueError):
            self.status(dict(self.payment, invoice="B"))

    def test_rounding(self):
        row = analyze([dict(self.invoice, gross="10.25")], [])[0]
        self.assertEqual(row["discount_eur"], Decimal("0.21"))
