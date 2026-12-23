"""Product revenue, demand, contribution, and ranking analysis."""
from __future__ import annotations
import pandas as pd
from src.sales_analysis import positive_sales


def product_performance(data: pd.DataFrame) -> pd.DataFrame:
    """Aggregate completed positive-sales metrics by stock code and description."""
    sales = positive_sales(data).copy()
    sales["ProductLabel"] = sales["Description"].fillna(
        "Description unavailable (StockCode " + sales["StockCode"].astype("string") + ")"
    )
    products = sales.groupby("StockCode", observed=True, sort=False).agg(
        Description=("ProductLabel", "first"), RevenueGBP=("Revenue", "sum"),
        QuantitySold=("Quantity", "sum"), InvoiceCount=("InvoiceNo", "nunique"),
        SalesLines=("InvoiceNo", "size"),
    )
    gross = products["RevenueGBP"].sum()
    products["RevenueContributionPct"] = products["RevenueGBP"] / gross * 100 if gross else 0.0
    return products.sort_values("RevenueGBP", ascending=False)


def top_products_by_revenue(data: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Return top n products ranked by gross positive-sales revenue."""
    return product_performance(data).head(n).copy()


def top_products_by_quantity(data: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Return top n products ranked by positive units sold."""
    return product_performance(data).sort_values("QuantitySold", ascending=False).head(n).copy()


def lowest_products_by_revenue(data: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Return the n lowest-revenue products among products with positive sales."""
    products = product_performance(data)
    return products.sort_values("RevenueGBP", ascending=True).head(n).copy()
