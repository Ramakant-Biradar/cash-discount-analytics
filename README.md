# Early payment discount analytics

**Accounts payable · Python · Power BI**

Which supplier discounts did we earn, which did we miss, and which payments need a second look? This project matches invoices to payment records and turns the results into a review list for finance teams.

![Illustrative report showing €100 captured, €60 missed and €40 to review](docs/dashboard.svg)

[Explore the results](examples/results.csv) · [See the Python logic](analysis.py) · [Build the Power BI report](docs/power-bi.md)

## A decision behind the numbers

Three fictional suppliers offered 2% off for payment within ten days. All invoices were issued on 1 March.

| Supplier | Invoice | Payment | Outcome |
|---|---:|---|---|
| Alder | €5,000 | €4,900 on 9 March | €100 saved |
| Birch | €3,000 | €3,000 on 14 March | €60 missed |
| Cedar | €2,000 | No matching payment | €40 to review |

**Start with Birch.** The payment went out three days after the deadline. Check when the invoice was approved and whether the next payment run fell outside the discount window.

**Reconcile Cedar separately.** A missing payment record could mean an incomplete export. Counting it as a loss would inflate confirmed missed discounts from €60 to €100.

## How it works

| Stage | What happens |
|---|---|
| 1 · Match | Python joins [invoices](data/invoices.csv) and [payments](data/payments.csv) by invoice ID. Duplicate invoice IDs and unknown payment references stop processing. |
| 2 · Calculate | Each invoice supplies its own rate and calendar-day window. Discounts round to the nearest cent, with half cents rounded up. |
| 3 · Classify | An exact discounted payment by the deadline counts as captured. A late full payment counts as missed. All other cases go to review. |
| 4 · Report | Power BI can filter the output by supplier and date, then show the invoice and reason behind each amount. |

## Run locally

Requires Python 3.10+ and the standard library. Run from the repository root.

```bash
python -m unittest -v
python analysis.py
```

Compare the generated `results.csv` with the [expected output](examples/results.csv). The [test suite](test_analysis.py) covers deadline handling, partial and multiple payments, missing records, rounding and invalid references.

## Scope

This public example uses synthetic EUR data and one discount tier per invoice. It assumes valid ISO dates, positive invoice amounts and globally unique invoice IDs. Multiple payments require manual review. The graphic is a static illustration. The [Power BI guide](docs/power-bi.md) includes the measures and layout for recreating the report without sharing company data.
