"""Export just the invoice fields used in the analysis."""
from datasets import load_dataset

source = load_dataset("sinabis-group/sinabis-100k-synthetic-zugferd-xrechnung",
                      split="train")
columns = ["invoice_number", "issue_date", "seller_name", "type_code",
           "currency", "grand_total", "skonto_pct"]
source.select_columns(columns).to_csv("train.csv", index=False)
