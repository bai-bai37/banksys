"""Numeric correlation helpers for analysis."""

from __future__ import annotations

import pandas as pd

from src.config import NUMERIC_COLUMNS


def numeric_correlation(df: pd.DataFrame, columns: list[str] | None = None) -> pd.DataFrame:
    """Pearson correlation matrix for selected numeric columns."""
    cols = columns or NUMERIC_COLUMNS
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise ValueError(f"Unknown columns: {missing}")
    if df.empty:
        return pd.DataFrame(index=cols, columns=cols, dtype=float)
    return df[cols].corr(numeric_only=True)
