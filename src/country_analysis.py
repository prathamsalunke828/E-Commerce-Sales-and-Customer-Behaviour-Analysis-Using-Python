"""Geographical breakdowns of completed positive sales."""
from __future__ import annotations
import pandas as pd
from src.sales_analysis import positive_sales


def country_performance(data: pd.DataFrame) -> pd.DataFrame:
    """Summarize revenue and customer/transaction coverage by country."""
    sales = positive_sales(data)
    result = sales.groupby("Country", observed=True, dropna=False).agg(
        RevenueGBP=("Revenue", "sum"), Transactions=("InvoiceNo", "nunique"),
        UnitsSold=("Quantity", "sum"), Customers=("CustomerID", "nunique"),
        SalesLines=("InvoiceNo", "size"),
    )
    return result.sort_values("RevenueGBP", ascending=False)
