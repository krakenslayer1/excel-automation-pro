import pandas as pd
import pytest
from excel_automation import clean_sales_data, build_report_from_data, build_pdf_report
from dashboard import filter_dashboard_data, dashboard_summaries


def sample():
    return pd.DataFrame({
        "Date": ["2025-01-02", "2025-01-03", "bad"],
        "Item": ["Widget", "Gadget", "Unknown"],
        "Area": ["North", "South", "East"],
        "Qty": [2, 3, 1],
        "Price": ["$10.00", "5.00", "4.00"],
    })


def test_alias_mapping_and_currency_number_parsing():
    cleaned, quality = clean_sales_data(sample())
    assert list(cleaned["sales_amount"].iloc[:2]) == [20, 15]
    assert quality["input_rows"] == 3 and quality["valid_rows"] == 2


def test_duplicates_are_removed():
    df = pd.concat([sample().iloc[[0]], sample().iloc[[0]]], ignore_index=True)
    cleaned, quality = clean_sales_data(df)
    assert len(cleaned) == 1 and quality["duplicates_removed"] == 1


def test_missing_required_column_raises():
    with pytest.raises(ValueError, match="Missing required columns"):
        clean_sales_data(pd.DataFrame({"Date": ["2025-01-01"]}))


def test_build_report_creates_sheets_and_currency(tmp_path):
    path, stats = build_report_from_data(sample(), tmp_path / "report.xlsx", currency="EUR")
    xls = pd.ExcelFile(path)
    assert {"Summary", "Monthly_Summary", "Product_Summary", "Region_Summary",
            "Cleaned_Data", "Data_Quality"} <= set(xls.sheet_names)
    assert stats["valid_rows"] == 2
    assert pd.read_excel(path, sheet_name="Summary", header=1).iloc[0, 1] == "EUR"


def test_pdf_report_is_created(tmp_path):
    xlsx, _ = build_report_from_data(sample(), tmp_path / "report.xlsx")
    pdf = build_pdf_report(xlsx, tmp_path / "report.pdf")
    assert pdf.exists() and pdf.stat().st_size > 500


def test_dashboard_filters_date_product_and_region():
    cleaned, _ = clean_sales_data(sample())
    filtered = filter_dashboard_data(
        cleaned,
        start_date=pd.Timestamp("2025-01-03").date(),
        end_date=pd.Timestamp("2025-01-03").date(),
        products=["Gadget"],
        regions=["South"],
    )
    assert len(filtered) == 1
    assert filtered.iloc[0]["sales_amount"] == 15


def test_dashboard_summaries_match_filtered_rows():
    cleaned, _ = clean_sales_data(sample())
    valid = filter_dashboard_data(cleaned)
    monthly, products, regions = dashboard_summaries(valid)
    assert monthly.iloc[0]["revenue"] == 35
    assert set(products["label"]) == {"Widget", "Gadget"}
    assert set(regions["label"]) == {"North", "South"}


def test_dashboard_empty_filter_returns_empty_summaries():
    cleaned, _ = clean_sales_data(sample())
    empty = filter_dashboard_data(cleaned, products=["not-a-real-product"])
    summaries = dashboard_summaries(empty)
    assert all(frame.empty for frame in summaries)


def test_empty_product_or_region_selection_returns_no_rows():
    cleaned, _ = clean_sales_data(sample())
    assert filter_dashboard_data(cleaned, products=[]).empty
    assert filter_dashboard_data(cleaned, regions=[]).empty


def test_builtin_demo_dataset_has_expected_management_totals():
    from pathlib import Path
    from excel_automation import load_data

    demo = load_data(Path(__file__).resolve().parents[1] / "sample_sales_data.csv")
    cleaned, quality = clean_sales_data(demo)
    valid = cleaned.loc[cleaned["data_quality_issue"].eq("")]
    assert quality["input_rows"] == 7
    assert quality["valid_rows"] == 5
    assert quality["rows_with_quality_issues"] == 2
    assert round(valid["sales_amount"].sum(), 2) == 132.50
    assert round(valid["quantity"].sum(), 2) == 12


def test_streamlit_app_source_compiles():
    from pathlib import Path

    source = Path(__file__).resolve().parents[1] / "app.py"
    compile(source.read_text(encoding="utf-8"), str(source), "exec")
