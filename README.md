# Excel Automation Pro

Turn messy spreadsheet exports into clean, reviewable sales reports.

## Current features
- One or multiple Excel (.xlsx/.xls) and CSV files
- Automatic column recognition for common English and Persian labels
- Currency-symbol and thousands-separator cleanup for numeric columns
- Date parsing with an optional day-first setting
- Duplicate removal and row-level data-quality flags
- Revenue, order, quantity and average-order-value KPIs
- Monthly, product and region summaries
- Formatted Excel workbook with charts
- PDF management summary
- Streamlit upload/download interface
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

Invalid rows are retained and flagged in Cleaned_Data but excluded from KPI calculations. The source file is never overwritten. Currency selection labels the report; it does not perform currency conversion.

## Run tests
```bash
pytest -q
```
GitHub Actions runs tests on pushes and pull requests.

## Demo
Use [sample_sales_data.csv](sample_sales_data.csv). It includes deliberately invalid data for quality-review demonstration.

## Service positioning
Python automation for spreadsheet cleanup, consolidation, KPI reporting and Excel/PDF delivery. Confirm client business rules, data sensitivity, date conventions and currency before accepting a job.

## Privacy and limitations
Do not upload confidential data to an untrusted deployment. Currency selection is a label only, not an FX conversion. Verify column mappings and output totals against the client's requirements before delivery.
