import pandas as pd
import pytest
from excel_automation import clean_sales_data, build_report

def sample():
    return pd.DataFrame({
        "Date":["2025-01-02","2025-01-03","bad"],
        "Item":["Widget","Gadget","Unknown"],
        "Area":["North","South","East"],
        "Qty":[2,3,1],
        "Price":[10,5,4],
    })

def test_alias_mapping_and_revenue():
    cleaned, quality=clean_sales_data(sample())
    assert list(cleaned["sales_amount"].iloc[:2]) == [20,15]
    assert quality["input_rows"] == 3
    assert quality["valid_rows"] == 2

def test_duplicates_are_removed():
    df=pd.concat([sample().iloc[[0]],sample().iloc[[0]]],ignore_index=True)
    cleaned, quality=clean_sales_data(df)
    assert len(cleaned)==1
    assert quality["duplicates_removed"]==1

def test_missing_required_column_raises():
    with pytest.raises(ValueError,match="Missing required columns"):
        clean_sales_data(pd.DataFrame({"Date":["2025-01-01"]}))

def test_build_report_creates_sheets(tmp_path):
    source=tmp_path/"input.csv"
    output=tmp_path/"report.xlsx"
    sample().to_csv(source,index=False)
    path,stats=build_report(source,output)
    assert path.exists()
    xls=pd.ExcelFile(path)
    assert {"Summary","Monthly_Summary","Product_Summary","Region_Summary","Cleaned_Data","Data_Quality"} <= set(xls.sheet_names)
    assert stats["valid_rows"]==2
