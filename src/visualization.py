"""Generate high-resolution charts for complete Online Retail II analyses."""
from __future__ import annotations
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import numpy as np
import pandas as pd
from src.sales_analysis import positive_sales, invoice_sales, monthly_sales, daily_sales
from src.product_analysis import top_products_by_revenue
from src.customer_analysis import top_customers_by_spending
from src.country_analysis import country_performance


PALETTE = "#2864A5"


def create_visualizations(data: pd.DataFrame, output_dir: str | Path,
                          correlation: pd.DataFrame | None = None,
                          outlier_limits: dict | None = None) -> list[Path]:
    """Save ten readable figures; all quantitative plots use the full clean data."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook", font_scale=0.92)
    paths: list[Path] = []

    def save(fig: plt.Figure, name: str) -> None:
        fig.tight_layout()
        path = out / name
        fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        paths.append(path)

    products = top_products_by_revenue(data, 10).sort_values("RevenueGBP")
    fig, ax = plt.subplots(figsize=(11, 7))
    ax.barh(products["Description"].str.slice(0, 54), products["RevenueGBP"], color=PALETTE)
    ax.set(title="Top 10 products by gross positive-sales revenue", xlabel="Revenue (£)", ylabel="Product description")
    ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("£{x:,.0f}"))
    save(fig, "top_10_products_by_revenue.png")

    countries = country_performance(data)
    country_top = countries.head(10).sort_values("RevenueGBP")
    fig, ax = plt.subplots(figsize=(10, 6))
    labels = ["Unknown country" if pd.isna(x) else str(x) for x in country_top.index]
    ax.barh(labels, country_top["RevenueGBP"], color="#4C956C")
    ax.set(title="Top 10 countries by gross positive-sales revenue", xlabel="Revenue (£)", ylabel="Country")
    ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("£{x:,.0f}"))
    save(fig, "country_wise_sales.png")

    monthly = monthly_sales(data)
    fig, ax = plt.subplots(figsize=(12, 5.8))
    ax.plot(monthly.index, monthly["RevenueGBP"], marker="o", linewidth=2, color=PALETTE, label="Gross positive-sales revenue")
    ax.set(title="Monthly gross positive-sales revenue", xlabel="Month", ylabel="Revenue (£)")
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("£{x:,.0f}"))
    ax.legend()
    save(fig, "monthly_revenue_trend.png")

    invoices = invoice_sales(data)
    invoice_revenue = invoices["TransactionRevenue"].to_numpy(dtype=float)
    invoice_revenue = invoice_revenue[invoice_revenue > 0]
    fig, ax = plt.subplots(figsize=(10, 5.8))
    bins = np.logspace(np.log10(invoice_revenue.min()), np.log10(invoice_revenue.max()), 55)
    ax.hist(invoice_revenue, bins=bins, color="#6C8EBF", edgecolor="white", linewidth=.3)
    ax.set_xscale("log")
    ax.set(title="Distribution of positive invoice revenue (log-scaled x-axis)",
           xlabel="Invoice revenue (£, log scale)", ylabel="Number of invoices")
    save(fig, "invoice_revenue_distribution.png")

    sales = positive_sales(data)
    quantities = sales["Quantity"].to_numpy(dtype=float)
    fig, ax = plt.subplots(figsize=(10, 5.8))
    bins = np.logspace(0, np.log10(max(2, quantities.max() + 1)), 50)
    ax.hist(quantities, bins=bins, color="#E09F3E", edgecolor="white", linewidth=.3)
    ax.set_xscale("log")
    ax.set(title="Distribution of positive units per sales line (log-scaled x-axis)",
           xlabel="Quantity per line (log scale)", ylabel="Number of sales lines")
    save(fig, "quantity_distribution.png")

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.scatter(sales["Quantity"], sales["UnitPrice"], s=4, alpha=.12, color=PALETTE, rasterized=True)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set(title="Quantity versus unit price for all positive-sales lines",
           xlabel="Quantity (units, log scale)", ylabel="Unit price (£, log scale)")
    save(fig, "quantity_vs_unit_price.png")

    q1, q3 = sales["Revenue"].quantile([.25, .75])
    iqr = q3 - q1
    upper = q3 + 1.5 * iqr
    outlier_count = int(sales["Revenue"].gt(upper).sum())
    fig, ax = plt.subplots(figsize=(8, 5.8))
    ax.boxplot(sales["Revenue"].to_numpy(dtype=float), vert=True, showfliers=False, patch_artist=True,
               boxprops={"facecolor": "#9CC5A1", "color": "#386641"},
               medianprops={"color": "#BC4749", "linewidth": 2}, whiskerprops={"color": "#386641"},
               capprops={"color": "#386641"})
    ax.set_yscale("log")
    ax.set(title="Positive sales-line revenue: IQR box plot (log scale)", ylabel="Line revenue (£, log scale)", xticks=[1], xticklabels=["All positive-sales lines"])
    ax.text(.02, .96, f"Tukey upper fence: £{upper:,.2f}\nAbove-fence lines: {outlier_count:,}\nFliers hidden for legibility; retained in data.",
            transform=ax.transAxes, va="top", fontsize=9, bbox={"facecolor":"white", "alpha":.85, "edgecolor":"#cccccc"})
    save(fig, "revenue_outlier_boxplot.png")

    if correlation is None:
        correlation = sales[["Quantity", "UnitPrice", "Revenue"]].corr()
    fig, ax = plt.subplots(figsize=(7.5, 6.5))
    sns.heatmap(correlation, annot=True, fmt=".2f", cmap="vlag", center=0, square=True,
                linewidths=.6, cbar_kws={"label": "Pearson correlation"}, ax=ax)
    ax.set(title="Correlation of positive-sales line metrics")
    save(fig, "sales_correlation_heatmap.png")

    customers = top_customers_by_spending(data, 10).sort_values("SpendGBP")
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh([str(int(v)) for v in customers.index], customers["SpendGBP"], color="#7A5195")
    ax.set(title="Top 10 identified customers by gross positive-sales spend", xlabel="Revenue (£)", ylabel="Customer ID")
    ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("£{x:,.0f}"))
    save(fig, "top_10_customers_by_revenue.png")

    daily = daily_sales(data)
    fig, ax = plt.subplots(figsize=(12, 5.8))
    ax.plot(daily.index, daily["Transactions"], color="#D1495B", linewidth=1.2, label="Distinct positive-sales invoices")
    ax.set(title="Daily completed positive-sales transaction counts", xlabel="Date", ylabel="Distinct invoices")
    ax.legend()
    save(fig, "daily_transaction_trend.png")
    return paths
