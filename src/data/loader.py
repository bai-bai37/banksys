"""Load and validate bank marketing datasets."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import CATEGORICAL_COLUMNS, FEATURE_COLUMNS, ID_COLUMN, TARGET_COLUMN, TRAIN_CSV


class DataLoadError(Exception):
    """Raised when dataset cannot be loaded or validated."""


def load_train_data(path: Path | None = None) -> pd.DataFrame:
    """Load training CSV and validate required columns."""
    csv_path = path or TRAIN_CSV
    if not csv_path.exists():
        raise DataLoadError(f"Training data not found: {csv_path}")

    df = pd.read_csv(csv_path)
    required = {ID_COLUMN, TARGET_COLUMN, *FEATURE_COLUMNS}
    missing = required - set(df.columns)
    if missing:
        raise DataLoadError(f"Missing columns in {csv_path.name}: {sorted(missing)}")

    return df


def get_category_options(df: pd.DataFrame) -> dict[str, list[str]]:
    """Return sorted unique values for each categorical column."""
    options: dict[str, list[str]] = {}
    for col in CATEGORICAL_COLUMNS:
        if col not in df.columns:
            continue
        options[col] = sorted(df[col].dropna().astype(str).unique().tolist())
    return options
