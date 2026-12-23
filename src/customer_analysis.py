"""Customer purchase behavior and coverage metrics."""
from __future__ import annotations
import pandas as pd
from src.sales_analysis import positive_sales


def customer_performance(data: pd.DataFrame) -> pd.DataFrame:
    """Aggregate positive sales by identified customer, excluding unknown IDs only here."""
    sales = positive_sales(data).dropna(subset=["CustomerID"]).copy()
    return sales.groupby("CustomerID", observed=True, sort=False).agg(
        SpendGBP=("Revenue", "sum"), PurchaseFrequency=("InvoiceNo", "nunique"),
        UnitsPurchased=("Quantity", "sum"), SalesLines=("InvoiceNo", "size"),
        FirstPurchase=("InvoiceDate", "min"), LastPurchase=("InvoiceDate", "max"),
        Country=("Country", "first"),
    ).sort_values("SpendGBP", ascending=False)


def top_customers_by_spending(data: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Return the n highest-spending customers with known IDs."""
    return customer_performance(data).head(n).copy()


def customer_summary(data: pd.DataFrame) -> dict:
    """Summarize identified customer coverage and repeat purchasing."""
    customers = customer_performance(data)
    missing_ids = data["CustomerID"].isna()
    repeat = customers["PurchaseFrequency"].gt(1)
    return {
        "total_rows": int(len(data)),
        "rows_missing_customer_id": int(missing_ids.sum()),
        "missing_customer_id_pct_of_rows": float(missing_ids.mean() * 100),
        "identified_positive_sales_customers": int(len(customers)),
        "repeat_customers": int(repeat.sum()),
        "repeat_customer_pct_of_identified": float(repeat.mean() * 100) if len(customers) else 0.0,
        "average_customer_spend_gbp": float(customers["SpendGBP"].mean()) if len(customers) else 0.0,
        "median_customer_spend_gbp": float(customers["SpendGBP"].median()) if len(customers) else 0.0,
        "average_purchase_frequency": float(customers["PurchaseFrequency"].mean()) if len(customers) else 0.0,
    }
