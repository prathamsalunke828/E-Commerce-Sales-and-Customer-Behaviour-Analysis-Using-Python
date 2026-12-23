"""Focused tests for analytical definitions and preservation rules."""
from pathlib import Path
import pandas as pd
import pytest
from src.data_cleaning import clean_retail_data
from src.sales_analysis import sales_kpis, invoice_sales, descriptive_stats
from src.product_analysis import product_performance
from src.customer_analysis import customer_summary
from src.country_analysis import country_performance
from src.visualization import create_visualizations


@pytest.fixture
def small_retail_data():
    rows = [
        ["100", "A", " Item   A ", 2, "2010-01-01 10:00:00", 5.0, 101, "United Kingdom", "Year 2009-2010"],
        ["100", "B", "Item B", 1, "2010-01-01 10:00:00", 5.0, 101, "United Kingdom", "Year 2009-2010"],
        ["200", "A", "Item A", 1, "2010-02-02 11:00:00", 20.0, 102, "France", "Year 2009-2010"],
        ["C300", "A", "Item A", -2, "2010-02-03 11:00:00", 5.0, 101, "United Kingdom", "Year 2009-2010"],
        ["400", "A", "Item A", -1, "2010-02-04 11:00:00", 0.0, 101, "United Kingdom", "Year 2009-2010"],
        ["500", "B", "Item B", 1, "2010-02-05 11:00:00", 0.0, None, "France", "Year 2009-2010"],
    ]
    cols = ["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID", "Country", "SourceSheet"]
    return pd.DataFrame(rows + [rows[0]], columns=cols)


def test_cleaning_removes_only_exact_duplicate_and_preserves_business_events(small_retail_data):
    raw = small_retail_data.copy(deep=True)
    clean, audit = clean_retail_data(raw)
    pd.testing.assert_frame_equal(raw, small_retail_data)
    assert len(clean) == 6
    assert audit["duplicate_rows_removed"] == 1
    assert clean["IsCancelled"].sum() == 1
    assert clean["IsReturn"].sum() == 1
    assert clean["CustomerID"].isna().sum() == 1
    assert clean.loc[clean.StockCode.eq("A"), "Description"].iloc[0] == "Item A"


def test_revenue_rules_separate_sales_cancellations_and_unpriced_returns(small_retail_data):
    clean, _ = clean_retail_data(small_retail_data)
    kpis = sales_kpis(clean)
    assert kpis["gross_positive_sales_revenue_gbp"] == pytest.approx(35.0)
    assert kpis["positive_sales_invoice_count"] == 2
    assert kpis["total_units_sold"] == 4
    assert kpis["cancellation_invoice_count"] == 1
    assert kpis["cancellation_negative_value_gbp"] == pytest.approx(10.0)
    assert kpis["return_line_count"] == 1
    assert kpis["unpriced_return_line_count"] == 1
    assert kpis["return_value_gbp"] is None
    assert kpis["net_positive_sales_less_returns_gbp"] is None


def test_product_customer_country_and_statistics_helpers(small_retail_data):
    clean, _ = clean_retail_data(small_retail_data)
    products = product_performance(clean)
    assert products.loc["A", "RevenueGBP"] == pytest.approx(30.0)
    assert products.loc["B", "RevenueGBP"] == pytest.approx(5.0)
    customer = customer_summary(clean)
    assert customer["rows_missing_customer_id"] == 1
    assert len(country_performance(clean)) == 2
    invoices = invoice_sales(clean)
    assert len(invoices) == 2
    stats, corr = descriptive_stats(clean)
    assert "median" in stats.columns and "q1" in stats.columns and "std_dev_sample" in stats.columns
    assert "Revenue" in corr.columns


def test_visualization_exports_ten_charts(small_retail_data, tmp_path):
    clean, _ = clean_retail_data(small_retail_data)
    _, corr = descriptive_stats(clean)
    outputs = create_visualizations(clean, tmp_path, correlation=corr)
    assert len(outputs) == 10
    assert all(path.is_file() and path.stat().st_size > 1_000 for path in outputs)
    assert {p.name for p in outputs} >= {"top_10_products_by_revenue.png", "daily_transaction_trend.png"}


def test_cleaning_requires_source_fields():
    with pytest.raises(ValueError, match="missing required columns"):
        clean_retail_data(pd.DataFrame({"InvoiceNo": ["1"]}))
