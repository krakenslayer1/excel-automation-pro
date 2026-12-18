# Excel Automation Pro

Turn messy Excel/CSV sales exports into clean, reviewable Excel reports with KPIs, breakdowns, data-quality checks, and charts.

## Features
- Excel (.xlsx/.xls) and CSV input
- Column-name normalization and common aliases
- Safe date and numeric parsing
- Duplicate removal and validation flags
- Revenue calculation and KPI summaries
- Monthly, product, and region summaries
- Formatted Excel output with charts
- Streamlit interface and command-line workflow

## Quick start (Google Colab)
1. Open the notebook: [Excel_Automation_Starter.ipynb](Excel_Automation_Starter.ipynb).
2. Run the cells from top to bottom.
3. Upload your own Excel/CSV file when prompted.
4. Download the generated report.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python excel_automation.py sample_sales_data.xlsx --output report.xlsx
```

## Run the web app
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Expected input columns
Required: Order Date, Product, Region, Quantity, Unit Price. Common aliases such as Date, Item, Qty, Price, and Area are supported. Order ID and Customer Email are optional.

## Output sheets
Summary, Monthly_Summary, Product_Summary, Region_Summary, Cleaned_Data, Data_Quality.

## Data handling
Invalid rows are retained and flagged in Cleaned_Data, but excluded from summary calculations. The tool does not invent missing prices or quantities. The sample dataset is fictional. Do not upload confidential client data without permission.

## Tests
Run `pytest -q`.

## Project status
Starter version for portfolio demonstration. Review business rules, currency conventions, and output requirements with each client before delivery.

## Service positioning
I build Python automations that clean spreadsheet exports, flag data-quality issues, calculate KPIs, and produce consistent Excel reports. Initial example packages: Basic $35, Standard $65, Advanced from $120; these are illustrative starting prices, not guaranteed market rates.


## Interactive web app
Run the Streamlit interface with `streamlit run app.py`. It accepts an Excel/CSV upload and provides a downloadable report.

## Google Colab notebook
Open [Excel_Automation_Pro_Colab.ipynb](Excel_Automation_Pro_Colab.ipynb) in Colab, run all cells, and upload your file when prompted.

## Sample data
Try [sample_sales_data.csv](sample_sales_data.csv). It includes a few deliberately invalid rows to demonstrate quality flags.

## Automated tests
Install dependencies and run `pytest -q`. GitHub Actions runs the test suite on pushes and pull requests.
