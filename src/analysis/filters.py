"""Filter training data for interactive analysis."""

from __future__ import annotations

import pandas as pd


def apply_filters(
    df: pd.DataFrame,
    filters: dict[str, list[str] | tuple[float, float] | None],
) -> pd.DataFrame:
    """Apply categorical and numeric range filters; empty filter means no constraint."""
    if df.empty or not filters:
        return df.copy()

    result = df.copy()
    for column, value in filters.items():
        if value is None:
            continue
        if column not in result.columns:
            continue

        if isinstance(value, list):
            if not value:
                continue
            result = result[result[column].astype(str).isin(value)]
        elif isinstance(value, tuple) and len(value) == 2:
            low, high = value
            numeric = pd.to_numeric(result[column], errors="coerce")
            result = result[(numeric >= low) & (numeric <= high)]

    return result.reset_index(drop=True)
