# Excel Automation Pro

Turn messy spreadsheet exports into clean, reviewable sales reports.

## Current features
- One or multiple Excel (.xlsx/.xls) and CSV files
- Automatic column recognition for common English and Persian labels
- Currency-symbol and thousands-separator cleanup for numeric columns
- Date parsing with an optional day-first setting
- Duplicate removal and row-level data-quality flags
- Revenue, order, quantity and average-order-value KPIs
- Interactive Streamlit dashboard with date, product and region filters
- Monthly revenue trend and product/region revenue charts
- Preview and CSV download of filtered valid rows
- Monthly, product and region summaries in the Excel workbook
- Formatted Excel workbook with charts and a PDF management summary
- Built-in synthetic demo mode for instant product walkthroughs
- Google Colab notebook and automated tests

## Run locally
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Run the command-line engine
```python
from excel_automation import build_report
path, quality = build_report("sales.csv", "report.xlsx", currency="EUR")
print(quality)
```

## Google Colab
Open [Excel_Automation_Pro_Colab.ipynb](Excel_Automation_Pro_Colab.ipynb), run all cells, and upload your file.

## Input columns
Required concepts: order date, product, region, quantity, unit price. Common alternatives such as Date, Item, Area, Qty, Price, plus selected Persian labels, are recognized. Order ID and customer email are optional.

## Output workbook
- Summary
- Monthly_Summary
- Product_Summary
- Region_Summary
- Cleaned_Data
- Data_Quality

Invalid rows are retained and flagged in Cleaned_Data but excluded from dashboard and KPI calculations. The source file is never overwritten. Currency selection labels the report; it does not perform currency conversion.

## Run tests
```bash
python -m pytest -q
```
GitHub Actions runs tests on pushes and pull requests.

## Demo
Launch the app and select **Try the built-in demo** to generate an interactive dashboard and downloadable Excel/PDF reports without uploading anything. The synthetic dataset is also available at [sample_sales_data.csv](sample_sales_data.csv). Expected demo KPIs with USD selected: 5 valid sales rows, 12 units, USD 132.50 revenue, and 2 rows flagged for review. See [DEMO_REPORT.md](DEMO_REPORT.md) for the sample management summary.

## Service positioning
Python automation for spreadsheet cleanup, consolidation, KPI reporting and Excel/PDF delivery. Confirm client business rules, data sensitivity, date conventions and currency before accepting a job.

## Privacy and limitations
Do not upload confidential data to an untrusted deployment. Currency selection is a label only, not an FX conversion. Profit or loss is not estimated because the current input schema does not require actual cost data. Verify column mappings and output totals against the client's requirements before delivery.
