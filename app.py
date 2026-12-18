from pathlib import Path
import tempfile
import pandas as pd
import streamlit as st
from excel_automation import load_data,build_report_from_data,build_pdf_report

st.set_page_config(page_title="Excel Automation Pro",page_icon="📊",layout="wide")
st.title("📊 Excel Automation Pro")
st.caption("Combine, clean and report on spreadsheet exports.")
st.write("Upload one or more Excel/CSV files. The originals are never overwritten.")
uploads=st.file_uploader("Upload files",type=["xlsx","xls","csv"],accept_multiple_files=True)
left,right=st.columns(2)
with left:
    currency=st.selectbox("Reporting currency",["USD","EUR","GBP","CHF","CAD","AUD","IRR","AED"],index=0)
with right:
    dayfirst=st.checkbox("Interpret ambiguous dates as day/month/year",value=False)
sheet=st.text_input("Excel sheet name or index",value="0")
if uploads and st.button("Generate Excel + PDF reports",type="primary"):
    try:
        try: selected_sheet=int(sheet)
        except ValueError: selected_sheet=sheet
        with tempfile.TemporaryDirectory() as tmp:
            frames=[]
            for i,uploaded in enumerate(uploads):
                suffix=Path(uploaded.name).suffix.lower()
                path=Path(tmp)/f"source_{i}{suffix}"
                path.write_bytes(uploaded.getvalue())
                frame=load_data(path,sheet_name=selected_sheet)
                frame["source_file"]=uploaded.name
                frames.append(frame)
            combined=pd.concat(frames,ignore_index=True,sort=False)
            xlsx=Path(tmp)/"sales_automation_report.xlsx"
            pdf=Path(tmp)/"sales_automation_report.pdf"
            xlsx,stats=build_report_from_data(combined,xlsx,currency=currency,dayfirst=dayfirst)
            build_pdf_report(xlsx,pdf,currency=currency)
            st.success(f"Processed {len(uploads)} file(s).")
            a,b,c=st.columns(3)
            a.metric("Input rows",stats["input_rows"])
            b.metric("Valid rows",stats["valid_rows"])
            c.metric("Rows to review",stats["rows_with_quality_issues"])
            st.json(stats)
            st.download_button("Download Excel workbook",xlsx.read_bytes(),"sales_automation_report.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
            st.download_button("Download PDF report",pdf.read_bytes(),"sales_automation_report.pdf","application/pdf")
    except Exception as exc:
        st.error(f"Could not generate report: {exc}")
st.divider()
st.caption("Privacy: files are processed in this app session. For sensitive customer files, deploy in a controlled environment and obtain permission before processing.")
