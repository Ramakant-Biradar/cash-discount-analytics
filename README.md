# Automated cash discount analysis & Power BI reporting

I built a Python workflow that reconciles supplier invoices with payments and generates a two-page Power BI report from a template. It replaces manual invoice matching, discount calculations and repeated dashboard setup.

**100,000 synthetic invoices · 83,782 simulated payments · 25,000 eligible invoices**

Paying on time does not guarantee a discount. In this simulation, **3,795 invoices were paid within the discount window at full price**. A check based on dates alone would have overstated savings by €5.22 million.

## Power BI dashboard

These are static exports from the refreshed report. Select an image to enlarge it.

### Cash discount overview

![Power BI overview of discounts offered, saved, missed and unresolved](PowerBI-1.png)

### Supplier analysis

The 10,071 invoices paid in full account for €13.83 million in missed discounts across 14 suppliers.

![Power BI supplier analysis with invoice details](PowerBI-2.png)

[**Download the interactive Power BI project**](https://github.com/Ramakant-Biradar/cash-discount-analytics/raw/refs/heads/main/PowerBI-Project.zip) · Extract the ZIP, open `CashDiscount.pbip` in Power BI Desktop and choose **Home → Refresh**. The report loads an embedded synthetic snapshot. No local file path changes are needed.

[Invoice source](https://huggingface.co/datasets/sinabis-group/sinabis-100k-synthetic-zugferd-xrechnung) · [Simulated payments](train_payments.csv) · [Python analysis](reconcile.py) · [Results CSV](examples/summary.csv)

## What I automated

| Step | What Python does | What the finance team can do |
|---|---|---|
| Match records | Join invoices to payments and check for duplicate or unknown references | Investigate missing evidence separately |
| Check discounts | Compare the payment date and amount with the supplier’s terms | Distinguish late payments from discounts missed despite paying on time |
| Build the report | Generate the Power BI model, measures and two report pages from a template | Filter by supplier and month, then trace a total to individual invoices |

The [public Python script](reconcile.py) reproduces the reconciliation. The dashboard generator is separate and is not included in this repository. The downloadable Power BI project contains its output with an embedded data snapshot.

## Results from the simulation

| Outcome | Invoices | Discount value | Finance follow-up |
|---|---:|---:|---|
| Captured | 10,001 | €13,830,230.75 | Reconcile the deduction |
| Full price after deadline | 6,276 | €8,608,706.22 | Check approval and payment scheduling |
| Full price within deadline | 3,795 | €5,222,845.97 | Check how payment terms were applied |
| Missing payment | 4,928 | €6,828,788.98 | Locate evidence before assigning a loss |
| **Total** | **25,000** | **€34,490,571.92** | |

These amounts describe a simulation. They do not measure actual company savings or establish why a discount was missed.

## Data and validation

- **100,000 invoices** from [SINABIS Group’s synthetic ZUGFeRD / XRechnung dataset](https://huggingface.co/datasets/sinabis-group/sinabis-100k-synthetic-zugferd-xrechnung), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The download script selects seven fields from the training split. The original invoice files remain on Hugging Face.
- **83,782 simulated payments** generated separately for this project. The published file adds payment dates and amounts to invoice references from SINABIS. Every payment matched an invoice. Payment dates are distinct from invoice due dates.
- **25,000 eligible invoices** with positive EUR totals, type 380 and a positive discount rate. The analysis uses the dataset’s 14-day window, rounds each discount to cents and allows a €0.05 payment difference.
- **25,000 of 25,000 classifications matched** when I compared this implementation with my original analysis export by invoice number. This checks consistency between implementations. The transactions themselves are synthetic.

## Reproduce the results

Use Python 3.10+ in a fresh environment. The first download requires internet access and uses the current Hugging Face training split.

```bash
git clone https://github.com/Ramakant-Biradar/cash-discount-analytics.git
cd cash-discount-analytics
python -m pip install datasets pandas
python download_invoices.py
python reconcile.py train.csv
```

Already have the original training CSV? Skip the download and run the last command with its path. Compare the printed summary with [the reference totals](examples/summary.csv). The script writes one row per eligible invoice to `settlements.csv`.

**Power BI** · Import `settlements.csv`. Use status as the category, invoice count for volume and the sum of discount_eur for value. Filter by supplier and issued date. Keep missing payments separate from confirmed outcomes.

<details>
<summary>Small offline example and tests</summary>

Run `python analysis.py` for the separate [three-invoice walkthrough](examples/results.csv) and `python -m unittest -v` for its tests. The [Power BI guide](docs/power-bi.md) uses this simplified example with 10-day terms and three categories. Its measures apply only to the walkthrough.

</details>
