"""Load and standardize the attached UCI Online Retail II workbook."""
from __future__ import annotations
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RAW_FILE = PROJECT_ROOT / "data" / "raw" / "online_retail_II.xlsx"
COLUMN_MAP = {
    "Invoice": "InvoiceNo", "StockCode": "StockCode", "Description": "Description",
    "Quantity": "Quantity", "InvoiceDate": "InvoiceDate", "Price": "UnitPrice",
    "Customer ID": "CustomerID", "Country": "Country",
}
REQUIRED_COLUMNS = list(COLUMN_MAP.values())


def load_raw_data(file_path: str | Path = DEFAULT_RAW_FILE,
                  sheets: list[str] | None = None) -> pd.DataFrame:
    """Read all workbook sheets and concatenate them, keeping every source row.

    Sheets are read sequentially to limit peak workbook memory. The source
    workbook is never modified. Invoice and stock codes are strings to preserve
    their identifiers and leading zeros.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Online Retail II workbook not found: {path}")
    frames: list[pd.DataFrame] = []
    with pd.ExcelFile(path, engine="openpyxl") as workbook:
        selected_sheets = sheets or workbook.sheet_names
        missing = set(selected_sheets) - set(workbook.sheet_names)
        if missing:
            raise ValueError(f"Workbook sheets not found: {sorted(missing)}")
        for sheet in selected_sheets:
            frame = pd.read_excel(
                workbook, sheet_name=sheet, engine="openpyxl",
                dtype={"Invoice": "string", "StockCode": "string", "Description": "string",
                       "Country": "string"},
            )
            frame = frame.rename(columns=COLUMN_MAP)
            absent = set(REQUIRED_COLUMNS) - set(frame.columns)
            if absent:
                raise ValueError(f"Sheet {sheet!r} is missing columns: {sorted(absent)}")
            frame["SourceSheet"] = sheet
            frames.append(frame.loc[:, REQUIRED_COLUMNS + ["SourceSheet"]])
    if not frames:
        raise ValueError("No workbook sheets were selected")
    data = pd.concat(frames, ignore_index=True, copy=False)
    return data


def load_clean_data(file_path: str | Path | None = None) -> pd.DataFrame:
    """Load the full processed CSV with suitable dtypes and parsed dates."""
    path = Path(file_path) if file_path else PROJECT_ROOT / "data" / "processed" / "cleaned_retail_data.csv"
    if not path.is_file():
        raise FileNotFoundError(f"Cleaned dataset not found: {path}; run the cleaning pipeline first")
    dtypes = {"InvoiceNo": "string", "StockCode": "string", "Description": "string",
              "Country": "category", "SourceSheet": "category"}
    data = pd.read_csv(path, dtype=dtypes, parse_dates=["InvoiceDate"], low_memory=False)
    if "CustomerID" in data.columns:
        data["CustomerID"] = pd.to_numeric(data["CustomerID"], errors="coerce").astype("Int64")
    return data
