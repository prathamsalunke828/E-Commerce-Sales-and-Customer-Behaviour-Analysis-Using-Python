"""Conservative preprocessing for Online Retail II transaction lines."""
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd
from src.data_loader import REQUIRED_COLUMNS


def _iqr_limits(values: pd.Series) -> tuple[float, float, float, float]:
    """Return Q1, Q3 and Tukey 1.5-IQR lower/upper limits."""
    clean = values.dropna()
    if clean.empty:
        return (float("nan"),) * 4
    q1, q3 = clean.quantile([0.25, 0.75])
    spread = q3 - q1
    return float(q1), float(q3), float(q1 - 1.5 * spread), float(q3 + 1.5 * spread)


def clean_retail_data(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Clean a copy of the raw records and return it with an audit summary.

    Exact duplicate rows are removed. Returns (negative quantity) and cancelled
    invoices (invoice number starts with C) are retained and separately flagged.
    Missing customer IDs are retained because the sales line remains valid.
    Zero/negative prices, zero quantities, missing values and IQR outliers are
    flagged—not silently deleted. Descriptions are whitespace-normalized; an
    empty description remains missing and analysis can label it by StockCode.
    """
    absent = set(REQUIRED_COLUMNS) - set(raw.columns)
    if absent:
        raise ValueError(f"Raw data is missing required columns: {sorted(absent)}")
    original = raw.copy(deep=True)
    summary: dict = {
        "rows_before": int(len(original)),
        "exact_duplicate_rows": int(original.duplicated(subset=REQUIRED_COLUMNS).sum()),
        "missing_before": {str(k): int(v) for k, v in original.isna().sum().items()},
    }
    data = original.drop_duplicates(subset=REQUIRED_COLUMNS, keep="first").copy()
    summary["rows_after_duplicate_removal"] = int(len(data))
    data["InvoiceNo"] = data["InvoiceNo"].astype("string").str.strip().str.upper()
    data["StockCode"] = data["StockCode"].astype("string").str.strip().str.upper()
    data["Description"] = data["Description"].astype("string").str.replace(r"\s+", " ", regex=True).str.strip()
    data["Description"] = data["Description"].replace("", pd.NA)
    data["Country"] = data["Country"].astype("string").str.replace(r"\s+", " ", regex=True).str.strip()
    data["Country"] = data["Country"].replace("", pd.NA)
    data["InvoiceDate"] = pd.to_datetime(data["InvoiceDate"], errors="coerce", dayfirst=True)
    data["Quantity"] = pd.to_numeric(data["Quantity"], errors="coerce")
    if data["Quantity"].dropna().mod(1).eq(0).all():
        data["Quantity"] = data["Quantity"].astype("Int64")
    data["UnitPrice"] = pd.to_numeric(data["UnitPrice"], errors="coerce")
    data["CustomerID"] = pd.to_numeric(data["CustomerID"], errors="coerce")
    if data["CustomerID"].dropna().mod(1).eq(0).all():
        data["CustomerID"] = data["CustomerID"].astype("Int64")

    data["IsCancelled"] = data["InvoiceNo"].str.startswith("C", na=False)
    data["IsReturn"] = data["Quantity"].lt(0) & ~data["IsCancelled"]
    data["IsZeroQuantity"] = data["Quantity"].eq(0).fillna(False)
    data["IsInvalidQuantity"] = data["Quantity"].isna() | data["IsZeroQuantity"]
    data["IsZeroOrNegativePrice"] = data["UnitPrice"].isna() | data["UnitPrice"].le(0)
    data["Revenue"] = data["Quantity"].astype("float64") * data["UnitPrice"]
    data["IsPositiveSale"] = (
        ~data["IsCancelled"] & data["Quantity"].gt(0) & data["UnitPrice"].gt(0)
    )
    positive = data.loc[data["IsPositiveSale"]]
    outlier_limits = {}
    for column in ["Quantity", "UnitPrice", "Revenue"]:
        q1, q3, lower, upper = _iqr_limits(positive[column])
        outlier_limits[column] = {"q1": q1, "q3": q3, "lower": lower, "upper": upper,
                                  "flagged_count": int(((positive[column] < lower) | (positive[column] > upper)).sum())}
        data[f"Is{column}IqrOutlier"] = data["IsPositiveSale"] & (
            data[column].lt(lower) | data[column].gt(upper)
        )
    summary.update({
        "rows_after_cleaning": int(len(data)),
        "missing_invoice_dates_after_parse": int(data["InvoiceDate"].isna().sum()),
        "missing_descriptions": int(data["Description"].isna().sum()),
        "missing_customer_ids": int(data["CustomerID"].isna().sum()),
        "missing_customer_ids_pct_of_rows": float(data["CustomerID"].isna().mean() * 100),
        "zero_quantity_rows": int(data["IsZeroQuantity"].sum()),
        "negative_quantity_rows_preserved": int(data["Quantity"].lt(0).sum()),
        "zero_or_negative_price_rows_preserved": int(data["IsZeroOrNegativePrice"].sum()),
        "cancelled_rows_preserved": int(data["IsCancelled"].sum()),
        "cancelled_invoice_count": int(data.loc[data["IsCancelled"], "InvoiceNo"].nunique()),
        "return_rows_preserved_excluding_cancellations": int(data["IsReturn"].sum()),
        "outlier_limits_positive_sales": outlier_limits,
        "duplicate_rows_removed": int(summary["exact_duplicate_rows"]),
    })
    if len(data) + summary["exact_duplicate_rows"] != len(original):
        raise AssertionError("Unexpected number of rows removed during exact deduplication")
    if data["IsCancelled"].sum() != summary["cancelled_rows_preserved"]:
        raise AssertionError("Cancellation flag validation failed")
    if data.loc[data["IsReturn"], "Quantity"].ge(0).any():
        raise AssertionError("Return flag validation failed")
    return data, summary


def clean_file(input_path: str | Path, output_path: str | Path,
               summary_path: str | Path | None = None) -> tuple[pd.DataFrame, dict]:
    """Load the original workbook, clean all rows, and save to a distinct CSV."""
    source, destination = Path(input_path), Path(output_path)
    if source.resolve() == destination.resolve():
        raise ValueError("Raw source and cleaned output must be different files")
    from src.data_loader import load_raw_data
    raw = load_raw_data(source)
    cleaned, summary = clean_retail_data(raw)
    destination.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(destination, index=False, date_format="%Y-%m-%d %H:%M:%S")
    if summary_path:
        path = Path(summary_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    return cleaned, summary
