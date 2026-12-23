"""Run the complete Online Retail II pipeline on both full workbook sheets."""
from __future__ import annotations
import gc
import json
from pathlib import Path
import pandas as pd
from src.data_loader import DEFAULT_RAW_FILE, PROJECT_ROOT, load_raw_data
from src.data_cleaning import clean_retail_data
from src.sales_analysis import sales_kpis, monthly_sales, daily_sales, descriptive_stats, positive_sales, invoice_sales
from src.product_analysis import product_performance, top_products_by_revenue, top_products_by_quantity, lowest_products_by_revenue
from src.customer_analysis import customer_performance, customer_summary, top_customers_by_spending
from src.country_analysis import country_performance
from src.visualization import create_visualizations


def _markdown_table(frame: pd.DataFrame, max_rows: int | None = None) -> str:
    """Render a small DataFrame as Markdown without extra dependencies."""
    view = frame.head(max_rows) if max_rows else frame
    view = view.reset_index()
    columns = [str(c) for c in view.columns]
    def fmt(value):
        if pd.isna(value):
            return "—"
        if isinstance(value, (float, int)):
            return f"{value:,.2f}" if isinstance(value, float) else f"{value:,}"
        return str(value).replace("|", "\\|")
    lines = ["| " + " | ".join(columns) + " |", "| " + " | ".join(["---"] * len(columns)) + " |"]
    for row in view.itertuples(index=False, name=None):
        lines.append("| " + " | ".join(fmt(value) for value in row) + " |")
    return "\n".join(lines)


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def run_pipeline(raw_path: str | Path = DEFAULT_RAW_FILE) -> dict:
    """Run analysis over all sheets/all rows and write reproducible artifacts."""
    raw_path = Path(raw_path)
    processed_dir = PROJECT_ROOT / "data" / "processed"
    report_dir = PROJECT_ROOT / "reports"
    output_reports = PROJECT_ROOT / "outputs" / "reports"
    chart_dir = PROJECT_ROOT / "outputs" / "visualizations"
    for folder in (processed_dir, report_dir, output_reports, chart_dir):
        folder.mkdir(parents=True, exist_ok=True)

    print(f"Loading all workbook sheets from {raw_path} …", flush=True)
    raw = load_raw_data(raw_path)
    raw_profile = {
        "raw_rows_loaded": int(len(raw)),
        "raw_columns": [c for c in raw.columns if c != "SourceSheet"],
        "sheet_row_counts": raw["SourceSheet"].value_counts().to_dict(),
        "raw_missing_values": {str(k): int(v) for k, v in raw.isna().sum().items()},
        "raw_duplicate_transaction_rows": int(raw.duplicated(
            subset=["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID", "Country"]
        ).sum()),
    }
    print(f"Loaded {len(raw):,} rows. Cleaning conservatively …", flush=True)
    clean, quality = clean_retail_data(raw)
    quality["raw_profile"] = raw_profile
    clean_path = processed_dir / "cleaned_retail_data.csv"
    clean.to_csv(clean_path, index=False, date_format="%Y-%m-%d %H:%M:%S")
    del raw
    gc.collect()
    print(f"Wrote {len(clean):,} cleaned rows to {clean_path}", flush=True)

    kpis = sales_kpis(clean)
    customers = customer_summary(clean)
    products = product_performance(clean)
    customers_table = customer_performance(clean)
    countries = country_performance(clean)
    monthly = monthly_sales(clean)
    daily = daily_sales(clean)
    stats, corr = descriptive_stats(clean)
    top_rev = top_products_by_revenue(clean)
    top_qty = top_products_by_quantity(clean)
    bottom = lowest_products_by_revenue(clean)
    top_cust = top_customers_by_spending(clean)
    figures = create_visualizations(clean, chart_dir, correlation=corr,
                                    outlier_limits=quality["outlier_limits_positive_sales"])

    stats.to_csv(output_reports / "statistical_summary.csv")
    corr.to_csv(output_reports / "sales_correlation.csv")
    monthly.to_csv(output_reports / "monthly_sales.csv")
    daily.to_csv(output_reports / "daily_sales.csv")
    products.to_csv(output_reports / "product_performance.csv")
    top_cust.to_csv(output_reports / "top_customers.csv")
    countries.to_csv(output_reports / "country_performance.csv")
    top_rev.to_csv(output_reports / "top_products_by_revenue.csv")
    top_qty.to_csv(output_reports / "top_products_by_quantity.csv")
    bottom.to_csv(output_reports / "lowest_products_by_revenue.csv")
    _write_json(output_reports / "quality_and_kpi_summary.json", {"quality": quality, "sales_kpis": kpis, "customer_summary": customers})
    _write_json(report_dir / "data_quality_summary.json", quality)

    positive = positive_sales(clean)
    weekday = positive.assign(Weekday=positive["InvoiceDate"].dt.day_name()).groupby("Weekday", observed=True)["Revenue"].sum()
    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    weekday = weekday.reindex(weekday_order).dropna().sort_values(ascending=False)
    peak_month = monthly["RevenueGBP"].idxmax()
    peak_day = weekday.index[0] if len(weekday) else "not available"
    best_country = countries.index[0]
    best_product = top_rev.iloc[0]
    best_customer = top_cust.iloc[0]
    product_label = str(best_product["Description"])
    country_label = "Unknown" if pd.isna(best_country) else str(best_country)
    top_month_revenue = float(monthly.loc[peak_month, "RevenueGBP"])
    top_country_revenue = float(countries.iloc[0]["RevenueGBP"])
    outlier = quality["outlier_limits_positive_sales"]["Revenue"]
    if kpis["priced_return_line_count"]:
        return_interpretation = (
            f"**{kpis['return_line_count']:,}** negative-quantity non-cancellation lines are potential returns; "
            f"{kpis['priced_return_line_count']:,} have positive recorded prices, with an estimated recorded-price value of "
            f"£{kpis['return_value_gbp']:,.2f}. This is not a verified refund amount."
        )
    else:
        return_interpretation = (
            f"**{kpis['return_line_count']:,}** negative-quantity non-cancellation lines are potential returns/adjustments; "
            f"all {kpis['unpriced_return_line_count']:,} are recorded with zero or missing price, so a monetary return value "
            "cannot be estimated from this dataset. Net sales after returns are therefore not calculated."
        )
    report = f'''# E-Commerce Sales and Customer Behaviour Analysis — Final Report

## Executive summary

This report analyzes the **full attached Online Retail II workbook**, all sheets and all rows. The source has {raw_profile['raw_rows_loaded']:,} transaction lines across {len(raw_profile['sheet_row_counts'])} workbook tabs. After removing {quality['duplicate_rows_removed']:,} exact duplicate transaction rows, the cleaned dataset contains {len(clean):,} rows. Gross positive-sales revenue for completed invoices is **£{kpis['gross_positive_sales_revenue_gbp']:,.2f}** across **{kpis['positive_sales_invoice_count']:,}** distinct invoices and **{kpis['total_units_sold']:,}** units. The largest gross positive-sales market is **{country_label}** (£{top_country_revenue:,.2f}); the highest-revenue product is **{product_label}**; and peak monthly sales occurred in **{peak_month:%B %Y}** (£{top_month_revenue:,.2f}).

> **Metric definition:** “Gross positive-sales revenue” sums `Quantity × UnitPrice` only for non-cancelled lines with positive quantity and positive unit price. Returns and cancellation invoices are retained and reported separately, rather than silently netted into gross sales. Amounts are in pounds sterling (GBP/£), as specified by UCI.

## Dataset source and business context

The dataset is the UCI Machine Learning Repository's [Online Retail II dataset](https://archive.ics.uci.edu/dataset/502/online+retail+ii), donated by Daqing Chen on 20 September 2019 and licensed **CC BY 4.0**. UCI describes it as transactions from a UK-registered, non-store online retailer that mainly sold unique all-occasion giftware; many customers were wholesalers. The coverage is 1 December 2009 through 9 December 2011. The data contain {raw_profile['raw_rows_loaded']:,} rows and eight transaction attributes. This context matters because wholesale orders can create very large quantities and invoice values, while cancellations, returns and missing customer IDs materially affect interpretation.

| Field | Meaning | Role / treatment |
|---|---|---|
| `InvoiceNo` | Transaction/invoice number; a leading `C` marks a cancellation | Identifier; preserved as text |
| `StockCode` | Product/item code | Identifier; preserved as text |
| `Description` | Product description | Text, whitespace-normalized; missing descriptions retained |
| `Quantity` | Units on the invoice line | Numeric; negative quantities can denote returns |
| `InvoiceDate` | Timestamp when the transaction was generated | Converted to datetime |
| `UnitPrice` | Unit price in GBP | Numeric; zero/negative values flagged and retained |
| `CustomerID` | Customer number | Nullable identifier; missing values retained |
| `Country` | Customer's country of residence | Category/text; whitespace-normalized |

## Data quality and preprocessing

- The raw workbook is retained in `data/raw/online_retail_II.xlsx`; the input is never overwritten.
- Exact duplicate transaction rows were removed once; no random row sampling was used.
- Invoice and stock identifiers remain strings; `InvoiceDate` is parsed as datetime; quantity and price are numeric; customer IDs are nullable integers.
- Text whitespace is normalized. Missing customer IDs remain missing because these sales can still be analyzed at product/country level; the customer-spend ranking excludes unknown IDs only for customer-specific aggregation.
- Zero quantity, zero/negative price, unparseable dates, missing descriptions, cancellations and returns are identified/flagged. No negative quantity or cancellation row is deleted.
- Potential positive-sales outliers are flagged using Tukey's 1.5×IQR rule on positive-sale quantity, unit price, and line revenue. **{outlier['flagged_count']:,}** positive-sales line revenues exceed the IQR upper fence of £{outlier['upper']:,.2f}; these remain in the dataset because they may be legitimate wholesale orders.
- {quality['missing_customer_ids']:,} rows have missing `CustomerID` (**{quality['missing_customer_ids_pct_of_rows']:.2f}%** of cleaned rows).

See `reports/data_quality_summary.json` and `outputs/reports/quality_and_kpi_summary.json` for complete counts and bounds.

## Sales performance

- Gross positive-sales revenue: **£{kpis['gross_positive_sales_revenue_gbp']:,.2f}**.
- Positive-sales invoices: **{kpis['positive_sales_invoice_count']:,}**; positive transaction lines: **{kpis['positive_sales_line_count']:,}**; units sold: **{kpis['total_units_sold']:,}**.
- Mean positive-sales line revenue: **£{kpis['average_transaction_line_revenue_gbp']:,.2f}**; mean invoice total: **£{kpis['average_positive_invoice_value_gbp']:,.2f}**; mean unit price: **£{kpis['average_unit_price_gbp']:,.2f}**.
- {return_interpretation}
- Cancellations: **{kpis['cancellation_invoice_count']:,}** invoices ({kpis['cancellation_line_count']:,} lines) marked by a leading `C`; negative cancellation line value totals **£{kpis['cancellation_negative_value_gbp']:,.2f}** in absolute terms. This is reported separately from returns and gross sales to avoid mixing transaction states.
- Highest-sales month: **{peak_month:%B %Y}**; strongest weekday by gross revenue: **{peak_day}**.

## Product analysis

Products below are ranked on completed positive-sales lines. Contribution is the product's share of gross positive-sales revenue.

### Top 10 by revenue

{_markdown_table(top_rev[['Description','RevenueGBP','QuantitySold','RevenueContributionPct']].rename(columns={'RevenueGBP':'Revenue (£)','QuantitySold':'Units','RevenueContributionPct':'Revenue share (%)'}),10)}

### Top 10 by quantity

{_markdown_table(top_qty[['Description','QuantitySold','RevenueGBP']].rename(columns={'QuantitySold':'Units','RevenueGBP':'Revenue (£)'}),10)}

### Lowest positive-revenue products

{_markdown_table(bottom[['Description','RevenueGBP','QuantitySold']].rename(columns={'RevenueGBP':'Revenue (£)','QuantitySold':'Units'}),10)}

## Customer behaviour

Among positive-sales records with a known customer ID, there are **{customers['identified_positive_sales_customers']:,}** identified customers. **{customers['repeat_customers']:,}** have more than one distinct positive-sales invoice (**{customers['repeat_customer_pct_of_identified']:.2f}%**). Mean total spend per identified customer is **£{customers['average_customer_spend_gbp']:,.2f}**; median is **£{customers['median_customer_spend_gbp']:,.2f}**. The highest-spending identified customer is **{int(best_customer.name)}** (£{best_customer['SpendGBP']:,.2f} across {int(best_customer['PurchaseFrequency'])} invoices). Missing IDs limit the completeness of individual-level repeat-purchase analysis.

{_markdown_table(top_cust[['SpendGBP','PurchaseFrequency','UnitsPurchased','Country']].rename(columns={'SpendGBP':'Spend (£)','PurchaseFrequency':'Invoices','UnitsPurchased':'Units'}),10)}

## Geographic performance

{_markdown_table(countries.head(10).rename(columns={'RevenueGBP':'Revenue (£)','Transactions':'Invoices','UnitsSold':'Units','Customers':'Known customers'}),10)}

Country revenue and customer rankings are descriptive of this historical dataset; they are not adjusted for customer mix, fulfillment costs, taxes or exchange-rate changes.

## Statistical analysis

The following summaries are computed over **positive completed sales lines**, except the explicitly labeled invoice-level revenue row. Sample variance and standard deviation use `ddof=1`; quartiles are empirical 25th/50th/75th percentiles.

{_markdown_table(stats.rename_axis('Measure').rename(columns={'mean':'Mean','median':'Median','mode':'Mode (up to 3)','minimum':'Minimum','maximum':'Maximum','range':'Range','variance_sample':'Sample variance','std_dev_sample':'Sample std. dev.','q1':'Q1','q2_median':'Q2','q3':'Q3'}))}

### Pearson correlations (positive sales-line measures)

{_markdown_table(corr.rename_axis('Measure'))}

The positive-sales quantity/revenue Pearson correlation is **r = {corr.loc['Quantity','Revenue']:.3f}**. Revenue is arithmetically defined as quantity multiplied by unit price, so this association is partly mechanical. Correlation alone does not establish causal relationships between customer behavior, price and sales. Stock codes such as “Manual” and postage services also rank among high-revenue line items; treat the ranking as sales line items, not exclusively physical merchandise SKUs.

## Business insights and recommendations

1. **Prioritize the actual revenue leaders.** The top product above has the largest observed gross sales contribution. Use product-level rankings to prioritize in-stock availability and review replenishment—then validate margins and stock constraints, which are not present in this dataset.
2. **Plan around seasonality carefully.** Revenue peaks in {peak_month:%B %Y}; compare monthly and daily tables when planning seasonal campaigns and fulfillment capacity. Two historic years are not enough to establish a stable forecast.
3. **Protect valuable customer relationships.** Use the identified-customer rankings to understand high-value buyers and repeat purchase patterns, while acknowledging {customers['missing_customer_id_pct_of_rows']:.2f}% missing customer IDs; improve capture/identity resolution before using customer-level KPIs operationally.
4. **Treat returns and cancellations as separate processes.** Monitor the separately measured cancellation and return indicators; investigate product, date and invoice patterns before attributing them to product defects or customer dissatisfaction.
5. **Investigate outliers; do not auto-delete them.** High line values may reflect wholesale purchases. Review flags alongside invoice, product and customer context before changing business records or summary metrics.
6. **Use country summaries with cost context.** Prioritize markets using revenue and customer data together with shipping cost, tax, service and margin data, none of which are included here.

## Limitations

The dataset is historical (2009–2011) and only represents recorded transactions. It contains no costs, inventory, marketing spend, delivery outcomes, customer demographics, profit margin or reason codes for returns/cancellations. Missing customer IDs restrict customer analytics. IQR outliers are statistical flags, not proof of errors. The observations are descriptive and do not establish causes.

## References

- Chen, D. (2019). [Online Retail II, UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii). DOI: 10.24432/C5CG6D. Licensed CC BY 4.0.
- Pandas documentation: https://pandas.pydata.org/docs/
- NumPy documentation: https://numpy.org/doc/
- Matplotlib documentation: https://matplotlib.org/stable/
- Seaborn documentation: https://seaborn.pydata.org/

## Figures

''' + "\n".join(f"![{p.stem.replace('_', ' ')}](../outputs/visualizations/{p.name})" for p in figures) + "\n"
    (report_dir / "final_analysis_report.md").write_text(report, encoding="utf-8")
    print(f"Positive-sales revenue: £{kpis['gross_positive_sales_revenue_gbp']:,.2f}")
    print(f"Products: {len(products):,}; identified customers: {len(customers_table):,}; countries: {len(countries):,}")
    print(f"Finished: {len(clean):,} clean rows; {len(figures)} charts; report: {report_dir / 'final_analysis_report.md'}")
    return {"quality": quality, "kpis": kpis, "customers": customers,
            "products": products, "countries": countries, "monthly": monthly,
            "daily": daily, "statistics": stats, "correlation": corr,
            "figures": figures, "clean_path": clean_path}


if __name__ == "__main__":
    run_pipeline()
