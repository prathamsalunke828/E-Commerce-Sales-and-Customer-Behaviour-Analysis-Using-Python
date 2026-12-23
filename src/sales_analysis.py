"""Sales performance metrics and transaction-level statistical summaries."""
from __future__ import annotations
import pandas as pd


def positive_sales(data: pd.DataFrame) -> pd.DataFrame:
    """Select valid positive completed sales; cancellations/returns remain elsewhere."""
    required = {"IsPositiveSale", "Revenue", "InvoiceNo", "InvoiceDate", "Quantity", "UnitPrice"}
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"Cleaned data is missing: {sorted(missing)}")
    return data.loc[data["IsPositiveSale"]].copy()


def invoice_sales(data: pd.DataFrame) -> pd.DataFrame:
    """Aggregate valid positive sales into completed invoice totals."""
    sales = positive_sales(data)
    grouping = {
        "InvoiceDate": ("InvoiceDate", "min"), "CustomerID": ("CustomerID", "first"),
        "Country": ("Country", "first"), "TotalQuantity": ("Quantity", "sum"),
        "TransactionRevenue": ("Revenue", "sum"), "LineCount": ("InvoiceNo", "size"),
    }
    return sales.groupby("InvoiceNo", observed=True, sort=False).agg(**grouping).reset_index()


def sales_kpis(data: pd.DataFrame) -> dict:
    """Compute audited gross sales, unit and invoice KPIs and treatment of returns."""
    sales = positive_sales(data)
    invoices = invoice_sales(data)
    return_lines = data.loc[data["IsReturn"]]
    priced_return_lines = return_lines.loc[return_lines["UnitPrice"].gt(0)]
    cancel_lines = data.loc[data["IsCancelled"] & data["Revenue"].lt(0)]
    gross = float(sales["Revenue"].sum())
    return_value = float(-priced_return_lines["Revenue"].clip(upper=0).sum()) if len(priced_return_lines) else None
    cancel_value = float(-cancel_lines["Revenue"].sum())
    return {
        "gross_positive_sales_revenue_gbp": gross,
        "positive_sales_invoice_count": int(invoices["InvoiceNo"].nunique()),
        "positive_sales_line_count": int(len(sales)),
        "total_units_sold": int(sales["Quantity"].sum()),
        "average_transaction_line_revenue_gbp": float(sales["Revenue"].mean()),
        "average_unit_price_gbp": float(sales["UnitPrice"].mean()),
        "average_positive_invoice_value_gbp": float(invoices["TransactionRevenue"].mean()),
        "return_line_count": int(len(data.loc[data["IsReturn"]])),
        "priced_return_line_count": int(len(priced_return_lines)),
        "unpriced_return_line_count": int(len(return_lines) - len(priced_return_lines)),
        "return_value_gbp": return_value,
        "cancellation_invoice_count": int(data.loc[data["IsCancelled"], "InvoiceNo"].nunique()),
        "cancellation_line_count": int(data["IsCancelled"].sum()),
        "cancellation_negative_value_gbp": cancel_value,
        "net_positive_sales_less_returns_gbp": gross - return_value if return_value is not None else None,
        "gross_sales_value_gbp": gross,
        "return_value_pct_of_gross": return_value / gross * 100 if gross and return_value is not None else None,
    }


def monthly_sales(data: pd.DataFrame) -> pd.DataFrame:
    """Return positive-sales revenue and invoice counts by calendar month."""
    sales = positive_sales(data).dropna(subset=["InvoiceDate"]).copy()
    sales["Month"] = sales["InvoiceDate"].dt.to_period("M").dt.to_timestamp()
    result = sales.groupby("Month", observed=True).agg(
        RevenueGBP=("Revenue", "sum"), Transactions=("InvoiceNo", "nunique"),
        UnitsSold=("Quantity", "sum"),
    )
    return result.sort_index()


def daily_sales(data: pd.DataFrame) -> pd.DataFrame:
    """Return positive-sales revenue and transaction counts by calendar day."""
    sales = positive_sales(data).dropna(subset=["InvoiceDate"]).copy()
    sales["Date"] = sales["InvoiceDate"].dt.floor("D")
    return sales.groupby("Date", observed=True).agg(
        RevenueGBP=("Revenue", "sum"), Transactions=("InvoiceNo", "nunique"),
    ).sort_index()


def descriptive_stats(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return requested descriptive statistics and Pearson correlations.

    Line-level numerical summaries use valid positive sales. Invoice-level
    revenue is separately summarized to match customer transaction behavior.
    """
    sales = positive_sales(data)
    invoices = invoice_sales(data)
    fields = {
        "Quantity_per_line": sales["Quantity"].astype("float64"),
        "UnitPrice_GBP": sales["UnitPrice"],
        "Revenue_per_line_GBP": sales["Revenue"],
        "Revenue_per_invoice_GBP": invoices["TransactionRevenue"],
    }
    rows = []
    for name, series in fields.items():
        values = series.dropna()
        modes = values.mode().head(3).tolist()
        rows.append({"variable": name, "count": int(values.count()), "mean": values.mean(),
                     "median": values.median(), "mode": "; ".join(f"{v:g}" for v in modes),
                     "minimum": values.min(), "maximum": values.max(),
                     "range": values.max() - values.min(), "variance_sample": values.var(ddof=1),
                     "std_dev_sample": values.std(ddof=1), "q1": values.quantile(.25),
                     "q2_median": values.quantile(.50), "q3": values.quantile(.75)})
    stats = pd.DataFrame(rows).set_index("variable")
    correlation = sales[["Quantity", "UnitPrice", "Revenue"]].corr(method="pearson")
    return stats, correlation
