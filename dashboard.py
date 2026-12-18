"""Reusable filtering helpers for the Streamlit sales dashboard."""
import pandas as pd


def filter_dashboard_data(data, start_date=None, end_date=None, products=None, regions=None):
    """Return a copy filtered by date, product and region selections."""
    required = {"order_date", "product", "region", "data_quality_issue"}
    missing = required.difference(data.columns)
    if missing:
        raise ValueError("Missing dashboard columns: " + ", ".join(sorted(missing)))

    result = data.loc[data["data_quality_issue"].eq("")].copy()
    result["order_date"] = pd.to_datetime(result["order_date"], errors="coerce")
    result = result.loc[result["order_date"].notna()]
    if start_date is not None:
        result = result.loc[result["order_date"].dt.date >= start_date]
    if end_date is not None:
        result = result.loc[result["order_date"].dt.date <= end_date]
    if products is not None:
        result = result.loc[result["product"].isin(products)]
    if regions is not None:
        result = result.loc[result["region"].isin(regions)]
    return result


def dashboard_summaries(data):
    """Build monthly, product and region revenue summaries from filtered rows."""
    if data.empty:
        empty = pd.DataFrame(columns=["label", "orders", "units_sold", "revenue"])
        return empty.copy(), empty.copy(), empty.copy()

    frame = data.copy()
    frame["month"] = pd.to_datetime(frame["order_date"]).dt.to_period("M").astype(str)

    def aggregate(column):
        return (
            frame.groupby(column, as_index=False)
            .agg(
                orders=("sales_amount", "count"),
                units_sold=("quantity", "sum"),
                revenue=("sales_amount", "sum"),
            )
            .rename(columns={column: "label"})
            .sort_values("revenue", ascending=False)
        )

    monthly = aggregate("month").sort_values("label")
    return monthly, aggregate("product"), aggregate("region")
