"""Excel/CSV sales-data cleaning, consolidation and reporting."""
from pathlib import Path
import re
import pandas as pd

ALIASES = {
    "order_id": ["order id","order_id","orderid","invoice id","transaction id","id"],
    "order_date": ["order date","order_date","orderdate","date","purchase date","invoice date","วันที่","تاریخ","تاریخ سفارش"],
    "product": ["product","item","product name","item name","สินค้า","محصول","کالا"],
    "region": ["region","area","territory","location","จังหวัด","منطقه","استان"],
    "quantity": ["quantity","qty","units","units sold","count","تعداد"],
    "unit_price": ["unit price","unit_price","price","unit cost","selling price","قیمت واحد"],
    "customer_email": ["customer email","email","customer_email","buyer email"],
}
REQUIRED=["order_date","product","region","quantity","unit_price"]

def _norm(value):
    return re.sub(r"[^a-z0-9\u0600-\u06ff]+"," ",str(value).strip().lower()).strip()

def map_columns(df):
    normalized={_norm(c):c for c in df.columns}
    rename={}
    for canonical,aliases in ALIASES.items():
        for alias in aliases:
            key=_norm(alias)
            if key in normalized:
                rename[normalized[key]]=canonical
                break
    return df.rename(columns=rename)

def load_data(file_path,sheet_name=0):
    path=Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")
    ext=path.suffix.lower()
    if ext==".csv":
        try:
            return pd.read_csv(path)
        except UnicodeDecodeError:
            return pd.read_csv(path,encoding="latin-1")
    if ext==".xlsx":
        return pd.read_excel(path,sheet_name=sheet_name)
    if ext==".xls":
        return pd.read_excel(path,sheet_name=sheet_name,engine="xlrd")
    raise ValueError("Supported formats are .xlsx, .xls and .csv")

def _number(series):
    text=series.astype("string").str.strip()
    negative=text.str.match(r"^\(.*\)$",na=False)
    text=text.str.replace(r"[,$€£¥₹\s]","",regex=True).str.replace(r"^\((.*)\)$",r"-\1",regex=True)
    values=pd.to_numeric(text,errors="coerce")
    values.loc[negative & values.ge(0)] = -values.loc[negative & values.ge(0)].abs()
    return values

def clean_sales_data(raw,dayfirst=False):
    df=map_columns(raw.copy())
    missing=[c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError("Missing required columns: "+", ".join(missing))
    df.columns=[str(c).strip().lower().replace(" ","_") for c in df.columns]
    input_rows=len(df)
    for col in ("product","region"):
        df[col]=df[col].astype("string").str.strip().str.replace(r"\s+"," ",regex=True)
        df[col]=df[col].replace("",pd.NA)
    if "order_id" in df:
        df["order_id"]=df["order_id"].astype("string").str.strip()
    if "customer_email" in df:
        df["customer_email"]=df["customer_email"].astype("string").str.strip().str.lower()
    df["order_date"]=pd.to_datetime(df["order_date"],errors="coerce",dayfirst=dayfirst)
    for col in ("quantity","unit_price"):
        df[col]=_number(df[col])
    duplicate_columns=[c for c in df.columns if c!="source_file"]
    duplicates=int(df.duplicated(subset=duplicate_columns).sum())
    df=df.drop_duplicates(subset=duplicate_columns).copy()
    df["sales_amount"]=df["quantity"]*df["unit_price"]
    df["data_quality_issue"]=""
    rules=[
        (df["order_date"].isna(),"Invalid or missing order date"),
        (df["product"].isna(),"Missing product"),
        (df["region"].isna(),"Missing region"),
        (df["quantity"].isna() | df["quantity"].le(0),"Invalid or missing quantity"),
        (df["unit_price"].isna() | df["unit_price"].lt(0),"Invalid or missing unit price"),
    ]
    for mask,label in rules:
        df.loc[mask,"data_quality_issue"]=df.loc[mask,"data_quality_issue"].map(
            lambda old:f"{old}; {label}" if old else label)
    quality={"input_rows":input_rows,"output_rows_after_deduplication":len(df),
        "duplicates_removed":duplicates,
        "rows_with_quality_issues":int(df["data_quality_issue"].ne("").sum()),
        "valid_rows":int(df["data_quality_issue"].eq("").sum())}
    return df,quality

def build_report_from_data(raw,output_path="sales_automation_report.xlsx",currency="USD",dayfirst=False):
    cleaned,quality=clean_sales_data(raw,dayfirst=dayfirst)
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
    products,regions=grouped("product"),grouped("region")
    kpis=pd.DataFrame([
        ["Currency",currency],["Total Revenue",round(float(valid.sales_amount.sum()),2)],
        ["Valid Orders",int(len(valid))],["Units Sold",float(valid.quantity.sum())],
        ["Average Order Value",round(float(valid.sales_amount.mean()),2)],
        ["Rows Requiring Review",quality["rows_with_quality_issues"]],
        ["Duplicates Removed",quality["duplicates_removed"]]],columns=["Metric","Value"])
    quality_df=pd.DataFrame([{"Metric":k,"Value":v} for k,v in quality.items()])
    output=Path(output_path);output.parent.mkdir(parents=True,exist_ok=True)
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
    wb=load_workbook(output);fill=PatternFill("solid",fgColor="1F4E78")
    for ws in wb.worksheets:
        ws.freeze_panes="A2";ws.auto_filter.ref=ws.dimensions
        for cell in ws[1]:
            cell.font=Font(bold=True,color="FFFFFF");cell.fill=fill
            cell.alignment=Alignment(horizontal="center")
        for cells in ws.columns:
            width=max((len(str(c.value)) if c.value is not None else 0) for c in cells)
            ws.column_dimensions[cells[0].column_letter].width=min(max(width+2,12),34)
    sw=wb["Summary"];sw["A1"]="SALES PERFORMANCE OVERVIEW"
    sw["A1"].font=Font(bold=True,size=16,color="1F4E78");sw.freeze_panes="A3"
    for cell in sw[2]:
        cell.font=Font(bold=True,color="FFFFFF");cell.fill=fill
    for name,title,kind in [("Monthly_Summary","Monthly Revenue","line"),("Product_Summary","Revenue by Product","bar")]:
        ws=wb[name]
        if ws.max_row>1:
            chart=LineChart() if kind=="line" else BarChart()
            chart.title=title;chart.y_axis.title=f"Revenue ({currency})"
            chart.add_data(Reference(ws,min_col=4,min_row=1,max_row=ws.max_row),titles_from_data=True)
            chart.set_categories(Reference(ws,min_col=1,min_row=2,max_row=ws.max_row))
            chart.height=8;chart.width=16;ws.add_chart(chart,"F2")
    wb.save(output)
    return output,quality

def build_report(input_path,output_path="sales_automation_report.xlsx",sheet_name=0,currency="USD",dayfirst=False):
    return build_report_from_data(load_data(input_path,sheet_name),output_path,currency,dayfirst)

def build_pdf_report(xlsx_path,pdf_path,currency="USD"):
    from openpyxl import load_workbook
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4,landscape
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle
    wb=load_workbook(xlsx_path,data_only=True)
    summary=list(wb["Summary"].values)
    rows=[list(r) for r in summary if any(v is not None for v in r)]
    monthly=list(wb["Monthly_Summary"].values)
    products=list(wb["Product_Summary"].values)
    doc=SimpleDocTemplate(str(pdf_path),pagesize=landscape(A4),rightMargin=28,leftMargin=28,topMargin=28,bottomMargin=28)
    styles=getSampleStyleSheet();story=[Paragraph("Sales Performance Report",styles["Title"]),
        Paragraph(f"Currency: {currency}",styles["Normal"]),Spacer(1,14)]
    for title,data in [("Key Metrics",rows),("Monthly Performance",monthly),("Product Performance",products[:11])]:
        story.append(Paragraph(title,styles["Heading2"]))
        table=Table(data,repeatRows=1 if title!="Key Metrics" else 0)
        table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1F4E78")),
            ("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),0.4,colors.grey),
            ("FONTNAME",(0,0),(-1,-1),"Helvetica"),("FONTSIZE",(0,0),(-1,-1),8),
            ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#EEF3F8")]),
            ("PADDING",(0,0),(-1,-1),5)]))
        story.extend([table,Spacer(1,12)])
    doc.build(story)
    return Path(pdf_path)
