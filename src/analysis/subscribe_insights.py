"""Subscribe-related analysis for charts."""

from __future__ import annotations

import pandas as pd

from src.config import NUMERIC_COLUMNS, TARGET_COLUMN


def numeric_subscribe_correlation(df: pd.DataFrame) -> pd.DataFrame:
    """Pearson correlation between numeric features and subscribe (yes=1)."""
    if TARGET_COLUMN not in df.columns:
        raise ValueError(f"Missing target column: {TARGET_COLUMN}")
    if df.empty:
        return pd.DataFrame(columns=["feature", "correlation_with_subscribe"])

    target = (df[TARGET_COLUMN] == "yes").astype(int)
    rows: list[dict[str, float | str]] = []
    for column in NUMERIC_COLUMNS:
        if column not in df.columns:
            continue
        corr = df[column].corr(target)
        rows.append({"feature": column, "correlation_with_subscribe": float(corr)})

    result = pd.DataFrame(rows)
    return result.sort_values("correlation_with_subscribe", key=abs, ascending=False)


def subscribe_counts(df: pd.DataFrame) -> pd.DataFrame:
    """Row counts grouped by subscribe label."""
    if TARGET_COLUMN not in df.columns:
        raise ValueError(f"Missing target column: {TARGET_COLUMN}")
    counts = df[TARGET_COLUMN].value_counts().reset_index()
    counts.columns = ["subscribe", "count"]
    return counts


def numeric_summary_by_subscribe(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Describe a numeric column grouped by subscribe."""
    if column not in df.columns:
        raise ValueError(f"Unknown column: {column}")
    if TARGET_COLUMN not in df.columns:
        raise ValueError(f"Missing target column: {TARGET_COLUMN}")

    grouped = df.groupby(TARGET_COLUMN)[column]
    summary = grouped.agg(["count", "mean", "median", "min", "max"]).reset_index()
    return summary
