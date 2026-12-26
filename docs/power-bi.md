# Build the Power BI report

Import [the example CSV](../examples/results.csv) through **Get data → Text/CSV** or use the file produced by Python. Name the table **Results**. Set issued and deadline to Date, gross and discount_eur to Fixed decimal number, and invoice to Text. The file uses a decimal point.

Create each measure separately.

```dax
Available EUR = SUM(Results[discount_eur])
```

```dax
Captured EUR = CALCULATE([Available EUR], Results[status] = "Captured")
```

```dax
Missed EUR = CALCULATE([Available EUR], Results[status] = "Missed")
```

```dax
Review EUR = CALCULATE([Available EUR], Results[status] = "Review")
```

```dax
Resolved capture rate = DIVIDE([Captured EUR], [Captured EUR] + [Missed EUR])
```

## Report layout

1. Place the three status amounts and the resolved capture rate in cards. Format amounts in euros and the rate as a percentage.
2. Add a stacked bar chart with supplier on the vertical axis, Available EUR as the value and status as the legend.
3. Add a table with invoice, deadline, gross, discount_eur, status and reason. Use supplier and issued date as slicers.

## Check the result

With all filters cleared, the cards should show €100 captured, €60 missed, €40 awaiting review and 62.5% captured among resolved discounts. Selecting Cedar should show a blank rate because the only invoice is unresolved. A zero would imply a known missed opportunity.
