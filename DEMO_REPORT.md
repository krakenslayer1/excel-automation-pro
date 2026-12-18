# Sample Management Report — Synthetic Sales Dataset

> **Demonstration only.** All records in this example are synthetic and do not represent a real company or customer.

## Executive summary

With the report currency set to USD, the sample dataset produces **USD 132.50** in revenue across **5 valid sales rows**, representing **12 units sold**. Average order value is **USD 26.50**.

| KPI | Demo result |
|---|---:|
| Source rows | 7 |
| Valid sales rows | 5 |
| Rows requiring review | 2 |
| Duplicate rows removed | 0 |
| Units sold | 12 |
| Revenue | USD 132.50 |
| Average order value | USD 26.50 |

## Monthly performance

| Month | Orders | Units | Revenue |
|---|---:|---:|---:|
| January 2025 | 3 | 6 | USD 46.50 |
| February 2025 | 2 | 6 | USD 86.00 |
| **Total** | **5** | **12** | **USD 132.50** |

## Revenue by product

| Product | Orders | Units | Revenue |
|---|---:|---:|---:|
| Desk Lamp | 1 | 4 | USD 75.00 |
| Widget | 2 | 3 | USD 30.00 |
| Gadget | 2 | 5 | USD 27.50 |

## Revenue by region

| Region | Orders | Units | Revenue |
|---|---:|---:|---:|
| West | 1 | 4 | USD 75.00 |
| North | 2 | 3 | USD 30.00 |
| South | 2 | 5 | USD 27.50 |

## Data-quality notes

Two records are deliberately included for review:
- One record has an invalid order date.
- One record has a negative quantity.

These rows remain visible in the cleaned-data output with a quality flag, but are excluded from revenue KPIs and dashboard charts.

## Important interpretation

- Revenue is calculated as quantity multiplied by unit price.
- Currency selection is a display label only; no exchange-rate conversion occurs.
- Profit is not calculated because the sample does not contain verified cost-of-goods data.
- Validate all totals against source data before making business decisions.
