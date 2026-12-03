"""Download, clean, and compress the UCI Online Retail dataset for the dashboard."""
from __future__ import annotations

import io
import zipfile
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
OUTPUT = DATA_DIR / "online_retail_clean.csv.gz"
SOURCE_URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    response = requests.get(SOURCE_URL, timeout=120)
    response.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        workbook_name = next(name for name in archive.namelist() if name.lower().endswith(".xlsx"))
        with archive.open(workbook_name) as workbook:
            raw = pd.read_excel(workbook, engine="openpyxl")

    raw.columns = [str(column).strip() for column in raw.columns]
    raw["InvoiceNo"] = raw["InvoiceNo"].astype("string").str.strip()
    raw["Description"] = raw["Description"].astype("string").str.strip()
    raw["InvoiceDate"] = pd.to_datetime(raw["InvoiceDate"], errors="coerce")
    raw["Quantity"] = pd.to_numeric(raw["Quantity"], errors="coerce")
    raw["UnitPrice"] = pd.to_numeric(raw["UnitPrice"], errors="coerce")
    raw["CustomerID"] = pd.to_numeric(raw["CustomerID"], errors="coerce")

    # Keep completed positive sales only. Cancellation invoices are marked with a leading C.
    valid = (
        raw["InvoiceNo"].notna()
        & ~raw["InvoiceNo"].str.upper().str.startswith("C", na=False)
        & raw["InvoiceDate"].notna()
        & raw["Description"].notna()
        & raw["Quantity"].gt(0)
        & raw["UnitPrice"].gt(0)
        & raw["Country"].notna()
    )
    clean = raw.loc[valid, ["InvoiceDate", "InvoiceNo", "StockCode", "Description", "Quantity", "UnitPrice", "CustomerID", "Country"]].copy()
    clean = clean.rename(
        columns={
            "InvoiceDate": "OrderDate",
            "StockCode": "ProductCode",
            "Description": "Product",
        }
    )
    clean["ProductCode"] = clean["ProductCode"].astype("string").str.strip()
    clean["CustomerID"] = clean["CustomerID"].map(lambda value: "" if pd.isna(value) else str(int(value)))
    clean["Revenue"] = (clean["Quantity"] * clean["UnitPrice"]).round(2)
    clean = clean.sort_values("OrderDate").reset_index(drop=True)
    clean.to_csv(OUTPUT, index=False, compression="gzip", date_format="%Y-%m-%d %H:%M:%S")

    print(f"Saved {len(clean):,} cleaned sales lines to {OUTPUT}")
    print(f"Date range: {clean['OrderDate'].min()} to {clean['OrderDate'].max()}")
    print(f"Countries: {clean['Country'].nunique():,}; products: {clean['ProductCode'].nunique():,}")
    print(f"Sales: GBP {clean['Revenue'].sum():,.2f}")
    print(f"Compressed file: {OUTPUT.stat().st_size / 1_000_000:.2f} MB")


if __name__ == "__main__":
    main()
