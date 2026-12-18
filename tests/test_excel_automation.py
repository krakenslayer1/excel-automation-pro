import pandas as pd
import pytest
from excel_automation import clean_sales_data,build_report,build_report_from_data,build_pdf_report

def sample():
    return pd.DataFrame({"Date":["2025-01-02","2025-01-03","bad"],
        "Item":["Widget","Gadget","Unknown"],"Area":["North","South","East"],
        "Qty":[2,3,1],"Price":["$10.00","5.00","4.00"]})

def test_alias_mapping_and_currency_number_parsing():
    cleaned,quality=clean_sales_data(sample())
    assert list(cleaned["sales_amount"].iloc[:2])==[20,15]
    assert quality["input_rows"]==3 and quality["valid_rows"]==2

def test_duplicates_are_removed():
    df=pd.concat([sample().iloc[[0]],sample().iloc[[0]]],ignore_index=True)
    cleaned,quality=clean_sales_data(df)
    assert len(cleaned)==1 and quality["duplicates_removed"]==1

def test_missing_required_column_raises():
    with pytest.raises(ValueError,match="Missing required columns"):
        clean_sales_data(pd.DataFrame({"Date":["2025-01-01"]}))

def test_build_report_creates_sheets_and_currency(tmp_path):
    path,stats=build_report_from_data(sample(),tmp_path/"report.xlsx",currency="EUR")
    xls=pd.ExcelFile(path)
    assert {"Summary","Monthly_Summary","Product_Summary","Region_Summary","Cleaned_Data","Data_Quality"}<=set(xls.sheet_names)
    assert stats["valid_rows"]==2
    assert pd.read_excel(path,sheet_name="Summary",header=1).iloc[0,1]=="EUR"

def test_multi_file_combination_and_pdf(tmp_path):
    df=pd.concat([sample().iloc[:2],sample().iloc[:2]],ignore_index=True)
    xlsx,_=build_report_from_data(df,tmp_path/"report.xlsx")
    pdf=build_pdf_report(xlsx,tmp_path/"report.pdf")
    assert pdf.exists() and pdf.stat().st_size>500
