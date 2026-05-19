from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

import numpy as np
import pandas as pd


CANONICAL_FIELDS = {
    "Order Date": ["order date", "date", "transaction date", "sale date", "invoice date"],
    "Ship Date": ["ship date", "shipping date", "delivery date"],
    "Order ID": ["order id", "order number", "invoice id", "invoice number", "transaction id"],
    "Customer ID": ["customer id", "customer", "client id", "buyer id"],
    "Segment": ["segment", "customer segment", "market segment"],
    "Region": ["region", "territory", "zone", "market"],
    "State": ["state", "province"],
    "City": ["city", "town"],
    "Category": ["category", "product category", "department"],
    "Sub-Category": ["sub-category", "subcategory", "sub category", "product subcategory"],
    "Product Name": ["product name", "product", "item", "sku name"],
    "Product ID": ["product id", "sku", "item id"],
    "Sales": ["sales", "revenue", "amount", "total sales", "net sales", "order value"],
    "Profit": ["profit", "gross profit", "net profit", "margin amount"],
    "Quantity": ["quantity", "qty", "units", "items sold"],
    "Discount": ["discount", "discount rate", "discount percent"],
}

REQUIRED_ANALYTIC_FIELDS = ["Sales"]


@dataclass
class PreparedData:
    frame: pd.DataFrame
    notes: list[str]
    source_name: str


def _normalize_label(value: object) -> str:
    return (
        str(value)
        .strip()
        .lower()
        .replace("_", " ")
        .replace("-", " ")
        .replace(".", " ")
    )


def _best_match(columns: list[str], target: str) -> str | None:
    normalized_columns = {_normalize_label(column): column for column in columns}
    aliases = [_normalize_label(target), *[_normalize_label(alias) for alias in CANONICAL_FIELDS[target]]]

    for alias in aliases:
        if alias in normalized_columns:
            return normalized_columns[alias]

    for normalized, original in normalized_columns.items():
        if any(alias in normalized or normalized in alias for alias in aliases):
            return original

    return None


def suggest_column_mapping(df: pd.DataFrame) -> dict[str, str | None]:
    """Suggest source columns for the canonical analytics schema."""
    columns = list(df.columns)
    return {target: _best_match(columns, target) for target in CANONICAL_FIELDS}


def read_uploaded_file(uploaded_file: BinaryIO) -> pd.DataFrame:
    """Read CSV or Excel content uploaded through Streamlit."""
    file_name = getattr(uploaded_file, "name", "").lower()
    if file_name.endswith((".xlsx", ".xls")):
        return pd.read_excel(uploaded_file)
    return pd.read_csv(uploaded_file)





def prepare_business_data(
    raw_df: pd.DataFrame,
    mapping: dict[str, str | None] | None = None,
    source_name: str = "Business data",
) -> PreparedData:
    """Normalize user-provided data into fields used by the dashboard."""
    if raw_df.empty:
        return PreparedData(pd.DataFrame(), ["No rows were found in the selected data."], source_name)

    mapping = mapping or suggest_column_mapping(raw_df)
    missing_required = [
        field for field in REQUIRED_ANALYTIC_FIELDS if not mapping.get(field)
    ]
    if missing_required:
        return PreparedData(
            pd.DataFrame(),
            [f"Missing required field mapping: {', '.join(missing_required)}."],
            source_name,
        )

    df = pd.DataFrame(index=raw_df.index)
    notes: list[str] = []

    for target in CANONICAL_FIELDS:
        source_column = mapping.get(target)
        if source_column and source_column in raw_df.columns:
            df[target] = raw_df[source_column]

    if "Sales" in df:
        df["Sales"] = pd.to_numeric(df["Sales"], errors="coerce").fillna(0)

    if "Profit" not in df:
        df["Profit"] = df["Sales"] * 0.15
        notes.append("Profit was not provided, so profit analysis uses a 15% estimated margin.")
    else:
        df["Profit"] = pd.to_numeric(df["Profit"], errors="coerce").fillna(0)

    if "Quantity" not in df:
        df["Quantity"] = 1
        notes.append("Quantity was not provided, so each row is treated as one unit.")
    else:
        df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").fillna(1)

    if "Discount" not in df:
        df["Discount"] = 0
    else:
        df["Discount"] = pd.to_numeric(df["Discount"], errors="coerce").fillna(0)

    if "Order Date" not in df:
        df["Order Date"] = pd.Timestamp.today().normalize()
        notes.append("Date was not provided, so all rows are analyzed as the current month.")
    else:
        df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")

    if "Ship Date" not in df:
        df["Ship Date"] = df["Order Date"]
    else:
        df["Ship Date"] = pd.to_datetime(df["Ship Date"], errors="coerce").fillna(df["Order Date"])

    df = df.dropna(subset=["Order Date"])
    df = df[df["Sales"] > 0].copy()

    string_columns = [
        "Order ID",
        "Customer ID",
        "Segment",
        "Region",
        "State",
        "City",
        "Category",
        "Sub-Category",
        "Product Name",
        "Product ID",
    ]
    for column in string_columns:
        if column in df.columns:
            df[column] = df[column].fillna("Unknown").astype(str).str.strip()
            df.loc[df[column].eq(""), column] = "Unknown"

    if "Order Date" in df:
        df["Order Year"] = df["Order Date"].dt.year
        df["Order Month"] = df["Order Date"].dt.month
        df["Order YearMonth"] = df["Order Date"].dt.to_period("M").astype(str)
        df["Month Start"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()
        df["Order Quarter"] = df["Order Date"].dt.to_period("Q").astype(str)
        df["Order DayOfWeek"] = df["Order Date"].dt.day_name()
    
    if "Ship Date" in df and "Order Date" in df:
        df["Processing Time"] = (df["Ship Date"] - df["Order Date"]).dt.days.fillna(0).clip(lower=0)
        
    df["Profit Margin"] = np.where(df["Sales"] > 0, df["Profit"] / df["Sales"], 0)
    df["Order Count"] = 1

    return PreparedData(df.sort_values("Order Date").reset_index(drop=True) if "Order Date" in df else df, notes, source_name)
