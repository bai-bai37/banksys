"""Chart-ready aggregations for the analysis UI."""

from __future__ import annotations

import pandas as pd

from src.config import TARGET_COLUMN


def category_counts(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Count rows per category value."""
    if column not in df.columns:
        raise ValueError(f"Unknown column: {column}")
    counts = df[column].value_counts().reset_index()
    counts.columns = ["category", "count"]
    return counts


def subscribe_rate_by_category(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Compute subscribe=yes rate grouped by a categorical column."""
    if column not in df.columns:
        raise ValueError(f"Unknown column: {column}")
    if TARGET_COLUMN not in df.columns:
        raise ValueError(f"Missing target column: {TARGET_COLUMN}")

    grouped = df.groupby(column, dropna=False)[TARGET_COLUMN]
    rates = grouped.apply(lambda s: (s == "yes").mean()).reset_index()
    rates.columns = [column, "subscribe_yes_rate"]
    return rates.sort_values("subscribe_yes_rate", ascending=False)
