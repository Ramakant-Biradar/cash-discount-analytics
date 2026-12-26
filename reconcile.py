"""Reconcile SINABIS invoices with the simulated payment export."""
import csv
import sys
from collections import Counter
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

TOLERANCE = Decimal("0.05")
WINDOW = 14


def classify(row, payment, gross, discount):
    if not payment:
        return "Missing payment"
    days = (date.fromisoformat(payment["payment_date"]) -
            date.fromisoformat(row["issue_date"])).days
    amount = Decimal(payment["paid_amount"])
    if days < 0:
        return "Review"
    if abs(amount - (gross - discount)) <= TOLERANCE and days <= WINDOW:
        return "Captured"
    if abs(amount - gross) <= TOLERANCE:
        return "Full on time" if days <= WINDOW else "Full late"
    return "Review"


def reconcile(invoices, payments):
    lookup = {}
    for payment in payments:
        key = payment["invoice_number"]
        if not key or key in lookup:
            raise ValueError("Missing or repeated payment reference")
        lookup[key] = payment
    seen = set()
    for row in invoices:
        key = row["invoice_number"]
        if not key or key in seen:
            raise ValueError("Missing or repeated invoice reference")
        seen.add(key)
        payment = lookup.pop(key, None)
        rate = Decimal(row["skonto_pct"] or "0")
        gross = Decimal(row["grand_total"])
        if rate <= 0 or row["type_code"] != "380" or row["currency"] != "EUR" or gross <= 0:
            continue
        discount = (gross * rate / 100).quantize(Decimal("0.01"), ROUND_HALF_UP)
        yield [key, row["seller_name"], row["issue_date"], gross, discount,
               classify(row, payment, gross, discount)]
    if lookup:
        raise ValueError("Payments without matching invoices")


if __name__ == "__main__":
    csv.field_size_limit(10_000_000)
    with open(sys.argv[1], encoding="utf-8-sig", newline="") as source, open(
        Path(__file__).parent / "train_payments.csv", encoding="utf-8-sig", newline=""
    ) as payments:
        rows = list(reconcile(csv.DictReader(source), csv.DictReader(payments)))
    counts, totals = Counter(), Counter()
    with open("settlements.csv", "w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["invoice", "supplier", "issued", "gross", "discount_eur", "status"])
        for row in rows:
            writer.writerow(row)
            counts[row[-1]] += 1
            totals[row[-1]] += row[-2]
    print("status,invoices,discount_eur")
    for status in sorted(counts):
        print(f"{status},{counts[status]},{totals[status]:.2f}")
