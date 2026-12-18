from pathlib import Path
import tempfile
import pandas as pd
import streamlit as st
from excel_automation import load_data, build_report_from_data, build_pdf_report, clean_sales_data
from dashboard import filter_dashboard_data, dashboard_summaries
from upload_security import validate_uploads

st.set_page_config(page_title="Excel Automation Pro", page_icon="📊", layout="wide")
st.title("📊 Excel Automation Pro")
st.caption("Combine, clean and explore sales spreadsheets.")
st.write("Upload one or more Excel/CSV files. The originals are never overwritten.")

mode = st.radio("Choose a data source", ["Try the built-in demo", "Upload your own files"], horizontal=True)
uploads = []
if mode == "Upload your own files":
    uploads = st.file_uploader("Upload one or more Excel/CSV files", type=["xlsx", "xls", "csv"], accept_multiple_files=True) or []
else:
    st.info("Demo mode uses synthetic sales records, including deliberately invalid rows for data-quality review.")

left, right = st.columns(2)
with left:
    currency = st.selectbox("Reporting currency", ["USD", "EUR", "GBP", "CHF", "CAD", "AUD", "IRR", "AED"])
with right:
    dayfirst = st.checkbox("Interpret ambiguous dates as day/month/year", value=False)
sheet = st.text_input("Excel sheet name or index", value="0")

can_analyze = mode == "Try the built-in demo" or bool(uploads)
if can_analyze and st.button("Analyze data and generate reports", type="primary"):
    try:
        try:
            validated_uploads = validate_uploads(uploads) if mode == "Upload your own files" else []
            selected_sheet = int(sheet)
        except ValueError:
            selected_sheet = sheet
        with tempfile.TemporaryDirectory() as tmp:
            frames = []
            if mode == "Try the built-in demo":
                demo_path = Path(__file__).parent / "sample_sales_data.csv"
                frame = load_data(demo_path)
                frame["source_file"] = "sample_sales_data.csv (synthetic demo)"
                frames.append(frame)
            else:
                for i, (uploaded, suffix) in enumerate(validated_uploads):
                    path = Path(tmp) / f"source_{i}{suffix}"
                    path.write_bytes(uploaded.getvalue())
                    frame = load_data(path, sheet_name=selected_sheet)
                    frame["source_file"] = uploaded.name
                    frames.append(frame)
            combined = pd.concat(frames, ignore_index=True, sort=False)
            cleaned, quality = clean_sales_data(combined, dayfirst=dayfirst)
            valid = cleaned.loc[cleaned["data_quality_issue"].eq("")].copy()
            if valid.empty:
                st.error("No valid rows remain. Review the input columns and data-quality flags.")
            else:
                xlsx = Path(tmp) / "sales_automation_report.xlsx"
                pdf = Path(tmp) / "sales_automation_report.pdf"
                xlsx, report_stats = build_report_from_data(combined, xlsx, currency=currency, dayfirst=dayfirst)
                build_pdf_report(xlsx, pdf, currency=currency)
                st.session_state["analysis_payload"] = {
                    "cleaned": cleaned, "quality": quality, "report_stats": report_stats,
                    "xlsx_bytes": xlsx.read_bytes(), "pdf_bytes": pdf.read_bytes(),
                    "currency": currency,
                    "source_label": "built-in synthetic demo" if mode == "Try the built-in demo" else f"{len(uploads)} uploaded file(s)",
                }
                st.success("Analysis complete. Change dashboard filters without re-uploading or re-running the analysis.")
    except Exception as exc:
        st.error(f"Could not generate report: {exc}")

payload = st.session_state.get("analysis_payload")
if payload is not None:
    cleaned = payload["cleaned"]
    quality = payload["quality"]
    currency_used = payload["currency"]
    valid = cleaned.loc[cleaned["data_quality_issue"].eq("")].copy()

    st.success(f"Loaded analysis from {payload['source_label']}.")
    st.subheader("Data quality")
    q1, q2, q3, q4 = st.columns(4)
    q1.metric("Input rows", quality["input_rows"])
    q2.metric("Valid rows", quality["valid_rows"])
    q3.metric("Rows to review", quality["rows_with_quality_issues"])
    q4.metric("Duplicates removed", quality["duplicates_removed"])

    st.subheader("Interactive sales dashboard")
    min_date = valid["order_date"].min().date()
    max_date = valid["order_date"].max().date()
    date_col, product_col, region_col = st.columns([1.3, 1, 1])
    with date_col:
        date_range = st.date_input(
            "Order date range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            key="dashboard_date_range",
        )
    with product_col:
        product_options = sorted(valid["product"].dropna().unique().tolist())
        selected_products = st.multiselect(
            "Products", product_options, default=product_options, key="dashboard_products"
        )
    with region_col:
        region_options = sorted(valid["region"].dropna().unique().tolist())
        selected_regions = st.multiselect(
            "Regions", region_options, default=region_options, key="dashboard_regions"
        )

    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
    elif isinstance(date_range, tuple) and len(date_range) == 1:
        start_date = end_date = date_range[0]
    else:
        start_date = end_date = date_range

    filtered = filter_dashboard_data(
        cleaned,
        start_date=start_date,
        end_date=end_date,
        products=selected_products,
        regions=selected_regions,
    )
    if filtered.empty:
        st.info("No valid sales match the selected filters.")
    else:
        total_revenue = float(filtered["sales_amount"].sum())
        total_orders = len(filtered)
        total_units = float(filtered["quantity"].sum())
        average_order = total_revenue / total_orders
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Revenue", f"{currency_used} {total_revenue:,.2f}")
        k2.metric("Orders", f"{total_orders:,}")
        k3.metric("Units sold", f"{total_units:,.2f}")
        k4.metric("Average order value", f"{currency_used} {average_order:,.2f}")

        monthly, products, regions = dashboard_summaries(filtered)
        chart_left, chart_right = st.columns(2)
        with chart_left:
            st.markdown("**Monthly revenue**")
            st.line_chart(monthly.set_index("label")["revenue"])
        with chart_right:
            st.markdown("**Revenue by product**")
            st.bar_chart(products.set_index("label")["revenue"])
        st.markdown("**Revenue by region**")
        st.bar_chart(regions.set_index("label")["revenue"])

        with st.expander("View filtered sales rows"):
            st.dataframe(
                filtered.drop(columns=["data_quality_issue"], errors="ignore"),
                use_container_width=True,
            )
        csv_bytes = filtered.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "Download filtered rows (CSV)",
            csv_bytes,
            "filtered_sales_rows.csv",
            "text/csv",
        )

    st.subheader("Download complete reports")
    st.caption(
        "The Excel workbook includes all valid and flagged rows, plus summary sheets. "
        "The PDF is a management summary."
    )
    d1, d2 = st.columns(2)
    d1.download_button(
        "Download Excel workbook",
        payload["xlsx_bytes"],
        "sales_automation_report.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    d2.download_button(
        "Download PDF report",
        payload["pdf_bytes"],
        "sales_automation_report.pdf",
        "application/pdf",
    )
    with st.expander("Full processing statistics"):
        st.json(payload["report_stats"])

st.divider()
st.caption(
    "Privacy: files are processed in this app session. For sensitive customer files, "
    "use a controlled deployment and obtain permission before processing. "
    "Currency is a report label only; no foreign-exchange conversion is performed."
)
