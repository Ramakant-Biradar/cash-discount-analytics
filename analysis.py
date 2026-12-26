"""Build a Power BI input table from two EUR exports."""
import csv
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def classify(gross, discount, issued, deadline, payments):
    if len(payments) != 1:
        return "Review", "Missing payment" if not payments else "Multiple payments"
    payment = payments[0]
    day = date.fromisoformat(payment["paid_on"])
    amount = Decimal(payment["amount"])
    if issued <= day <= deadline and amount == gross - discount:
        return "Captured", "Discount applied on time"
    if day > deadline and amount == gross:
        return "Missed", "Full payment after deadline"
    return "Review", "Check payment date or amount"


def analyze(invoices, payments):
    by_id = defaultdict(list)
    for payment in payments:
        by_id[payment["invoice"]].append(payment)

    results = []
    seen = set()
    for row in invoices:
        key = row["invoice"]
        if not key.strip() or key in seen:
            raise ValueError(f"Missing or duplicate invoice ID: {key!r}")
        seen.add(key)
        issued = date.fromisoformat(row["issued"])
        days = int(row["days"])
        gross = Decimal(row["gross"])
        rate = Decimal(row["rate_pct"])
        if gross <= 0 or not 0 < rate < 100 or days < 0:
            raise ValueError(f"Invalid invoice terms for {key}")
        deadline = issued + timedelta(days=days)
        discount = (gross * rate / 100).quantize(Decimal("0.01"), ROUND_HALF_UP)
        status, reason = classify(gross, discount, issued, deadline, by_id[key])
        results.append(dict(row, deadline=deadline, discount_eur=discount,
                            status=status, reason=reason))
    if by_id.keys() - seen:
        raise ValueError("Payment refers to an unknown invoice")
    if not results:
        raise ValueError("Empty invoice export")
    return results


def read_csv(name):
    with (ROOT / "data" / name).open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


if __name__ == "__main__":
    rows = analyze(read_csv("invoices.csv"), read_csv("payments.csv"))
    with (ROOT / "results.csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} invoices to results.csv")
