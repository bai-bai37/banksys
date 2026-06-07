"""Dataset summary statistics."""

from __future__ import annotations

import pandas as pd

from src.config import TARGET_COLUMN


def compute_summary(df: pd.DataFrame) -> dict:
    """Compute high-level dataset summary for the analysis page."""
    if df.empty:
        return {
            "row_count": 0,
            "column_count": 0,
            "subscribe_yes_rate": 0.0,
            "subscribe_counts": {},
        }

    subscribe_counts = df[TARGET_COLUMN].value_counts().to_dict()
    yes_count = int(subscribe_counts.get("yes", 0))
    total = len(df)
    yes_rate = yes_count / total if total else 0.0

    return {
        "row_count": total,
        "column_count": len(df.columns),
        "subscribe_yes_rate": yes_rate,
        "subscribe_counts": {str(k): int(v) for k, v in subscribe_counts.items()},
    }


def numeric_describe(df: pd.DataFrame, column: str) -> pd.Series:
    """Return describe stats for a numeric column."""
    if column not in df.columns:
        raise ValueError(f"Unknown column: {column}")
    return df[column].describe()
