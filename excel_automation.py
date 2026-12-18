"""Reusable Excel/CSV cleaning and sales-report generation."""
from pathlib import Path
import pandas as pd

ALIASES = {
    "order_id": ["order id", "order_id", "orderid", "id"],
    "order_date": ["order date", "date", "order_date"],
    "product": ["product", "item", "product name"],
    "region": ["region", "area", "territory"],
    "quantity": ["quantity", "qty", "units"],
    "unit_price": ["unit price", "price", "unit_price", "unit cost"],
    "customer_email": ["customer email", "email", "customer_email"],
}

def _norm(value):
    return " ".join(str(value).strip().lower().replace("_", " ").split())

def load_data(file_path, sheet_name=0):
    path=Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")
    if path.suffix.lower()==".csv":
        return pd.read_csv(path)
    if path.suffix.lower() in {".xlsx",".xls"}:
        return pd.read_excel(path,sheet_name=sheet_name)
    raise ValueError("Supported formats are .xlsx, .xls and .csv")

def map_columns(df):
    normalized={_norm(c):c for c in df.columns}
    rename={}
    for canonical,aliases in ALIASES.items():
        for alias in aliases:
            if _norm(alias) in normalized:
                rename[normalized[_norm(alias)]]=canonical
                break
    return df.rename(columns=rename)

def clean_sales_data(raw):
    df=map_columns(raw.copy())
    required=["order_date","product","region","quantity","unit_price"]
    missing=[c for c in required if c not in df.columns]
    if missing:
        raise ValueError("Missing required columns: "+", ".join(missing))
    df.columns=[str(c).strip().lower().replace(" ","_") for c in df.columns]
    input_rows=len(df)
    for col in ("product","region"):
        df[col]=df[col].astype("string").str.strip().str.replace(r"\\s+"," ",regex=True).str.title()
    if "order_id" in df:
        df["order_id"]=df["order_id"].astype("string").str.strip()
    if "customer_email" in df:
        df["customer_email"]=df["customer_email"].astype("string").str.strip().str.lower()
    df["order_date"]=pd.to_datetime(df["order_date"],errors="coerce")
    for col in ("quantity","unit_price"):
        df[col]=pd.to_numeric(df[col],errors="coerce")
    duplicates=int(df.duplicated().sum())
    df=df.drop_duplicates().copy()
    df["sales_amount"]=df["quantity"]*df["unit_price"]
    df["data_quality_issue"]=""
    rules=[
        (df["order_date"].isna(),"Invalid or missing order date"),
        (df["product"].isna() | df["product"].str.len().eq(0),"Missing product"),
        (df["region"].isna() | df["region"].str.len().eq(0),"Missing region"),
        (df["quantity"].isna() | df["quantity"].le(0),"Invalid or missing quantity"),
        (df["unit_price"].isna() | df["unit_price"].lt(0),"Invalid or missing unit price"),
    ]
    for mask,label in rules:
        df.loc[mask,"data_quality_issue"]=df.loc[mask,"data_quality_issue"].map(
            lambda old: f"{old}; {label}" if old else label)
    quality={
        "input_rows":input_rows,
        "output_rows_after_deduplication":len(df),
        "duplicates_removed":duplicates,
        "rows_with_quality_issues":int(df["data_quality_issue"].ne("").sum()),
        "valid_rows":int(df["data_quality_issue"].eq("").sum()),
    }
    return df,quality

def build_report(input_path,output_path="sales_automation_report.xlsx",sheet_name=0):
    raw=load_data(input_path,sheet_name)
    cleaned,quality=clean_sales_data(raw)
    valid=cleaned.loc[cleaned["data_quality_issue"].eq("")].copy()
    if valid.empty:
        raise ValueError("No valid rows remain after data validation.")
    valid["month"]=valid["order_date"].dt.to_period("M").astype(str)
    def grouped(column):
        return valid.groupby(column,as_index=False).agg(
            orders=("sales_amount","count"),units_sold=("quantity","sum"),
            revenue=("sales_amount","sum")).sort_values("revenue",ascending=False)
    monthly=valid.groupby("month",as_index=False).agg(
        orders=("sales_amount","count"),units_sold=("quantity","sum"),
        revenue=("sales_amount","sum")).sort_values("month")
    products=grouped("product")
    regions=grouped("region")
    kpis=pd.DataFrame([
        ["Total Revenue",round(float(valid.sales_amount.sum()),2)],
        ["Valid Orders",int(len(valid))],["Units Sold",int(valid.quantity.sum())],
        ["Average Order Value",round(float(valid.sales_amount.mean()),2)],
        ["Rows Requiring Review",quality["rows_with_quality_issues"]],
        ["Duplicates Removed",quality["duplicates_removed"]],
    ],columns=["Metric","Value"])
    quality_df=pd.DataFrame([{"Metric":k,"Value":v} for k,v in quality.items()])
    output=Path(output_path); output.parent.mkdir(parents=True,exist_ok=True)
    with pd.ExcelWriter(output,engine="openpyxl",datetime_format="yyyy-mm-dd") as writer:
        kpis.to_excel(writer,sheet_name="Summary",index=False,startrow=1)
        monthly.to_excel(writer,sheet_name="Monthly_Summary",index=False)
        products.to_excel(writer,sheet_name="Product_Summary",index=False)
        regions.to_excel(writer,sheet_name="Region_Summary",index=False)
        cleaned.to_excel(writer,sheet_name="Cleaned_Data",index=False)
        quality_df.to_excel(writer,sheet_name="Data_Quality",index=False)
    from openpyxl import load_workbook
    from openpyxl.styles import Font,PatternFill,Alignment
    from openpyxl.chart import BarChart,LineChart,Reference
    wb=load_workbook(output)
    fill=PatternFill("solid",fgColor="1F4E78")
    for ws in wb.worksheets:
        ws.freeze_panes="A2"; ws.auto_filter.ref=ws.dimensions
        for cell in ws[1]:
            cell.font=Font(bold=True,color="FFFFFF"); cell.fill=fill
            cell.alignment=Alignment(horizontal="center")
        for cells in ws.columns:
            width=max((len(str(c.value)) if c.value is not None else 0) for c in cells)
            ws.column_dimensions[cells[0].column_letter].width=min(max(width+2,12),34)
    sw=wb["Summary"]; sw["A1"]="SALES PERFORMANCE OVERVIEW"
    sw["A1"].font=Font(bold=True,size=16,color="1F4E78"); sw.freeze_panes="A3"
    for cell in sw[2]:
        cell.font=Font(bold=True,color="FFFFFF"); cell.fill=fill
    for sheet,title,kind in [("Monthly_Summary","Monthly Revenue","line"),("Product_Summary","Revenue by Product","bar")]:
        ws=wb[sheet]
        if ws.max_row>1:
            chart=LineChart() if kind=="line" else BarChart()
            chart.title=title; chart.y_axis.title="Revenue"
            chart.add_data(Reference(ws,min_col=4,min_row=1,max_row=ws.max_row),titles_from_data=True)
            chart.set_categories(Reference(ws,min_col=1,min_row=2,max_row=ws.max_row))
            chart.height=8; chart.width=16; ws.add_chart(chart,"F2")
    wb.save(output)
    return output,quality
