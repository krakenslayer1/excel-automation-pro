from pathlib import Path
import tempfile
import streamlit as st
import pandas as pd
from excel_automation import build_report

st.set_page_config(page_title="Excel Automation Pro", page_icon="📊", layout="wide")
st.title("📊 Excel Automation Pro")
st.caption("Clean spreadsheet exports and generate reviewable Excel sales reports.")
st.write("Upload an Excel or CSV file. Your original file is not modified.")
uploaded=st.file_uploader("Choose an Excel or CSV file", type=["xlsx","xls","csv"])
sheet=st.text_input("Excel sheet name or index", value="0", help="Ignored for CSV files.")
if uploaded:
    st.info(f"File: {uploaded.name} · {uploaded.size:,} bytes")
    if st.button("Generate report", type="primary"):
        with st.spinner("Cleaning data and building workbook..."):
            suffix=Path(uploaded.name).suffix.lower()
            with tempfile.TemporaryDirectory() as tmp:
                source=Path(tmp)/("input"+suffix)
                output=Path(tmp)/"sales_automation_report.xlsx"
                source.write_bytes(uploaded.getvalue())
                try:
                    selected_sheet=int(sheet)
                except ValueError:
                    selected_sheet=sheet
                try:
                    report,stats=build_report(source,output,sheet_name=selected_sheet)
                    st.success("Report generated.")
                    a,b,c=st.columns(3)
                    a.metric("Input rows",stats["input_rows"])
                    b.metric("Valid rows",stats["valid_rows"])
                    c.metric("Rows to review",stats["rows_with_quality_issues"])
                    st.json(stats)
                    st.download_button("Download Excel report",data=report.read_bytes(),
                        file_name="sales_automation_report.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                except Exception as exc:
                    st.error(str(exc))
st.divider()
st.caption("Privacy: files are processed for this app session. Do not upload sensitive or confidential data unless you control the hosting environment and have permission.")
