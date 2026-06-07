"""Batch prediction for unlabeled CSV files."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import FEATURE_COLUMNS, ID_COLUMN, METRICS_PATH, MODEL_PATH
from src.model.predict import PredictionError, load_model, load_threshold


class BatchPredictionError(PredictionError):
    """Raised when batch prediction input is invalid."""


def validate_batch_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure batch input contains required feature columns."""
    if df.empty:
        raise BatchPredictionError("Uploaded file has no rows")
    missing = [col for col in FEATURE_COLUMNS if col not in df.columns]
    if missing:
        raise BatchPredictionError(f"Missing columns: {', '.join(missing)}")
    return df[FEATURE_COLUMNS].copy()


def predict_batch(
    df: pd.DataFrame,
    model_path: Path = MODEL_PATH,
    metrics_path: Path = METRICS_PATH,
) -> pd.DataFrame:
    """Predict subscribe label and probability for each row."""
    features = validate_batch_frame(df)
    model = load_model(model_path)
    threshold = load_threshold(metrics_path)

    proba = model.predict_proba(features)
    classes = list(model.classes_)
    if 1 not in classes:
        raise BatchPredictionError("Model does not expose positive class label 1")
    yes_index = classes.index(1)
    yes_proba = proba[:, yes_index]
    labels = ["yes" if p >= threshold else "no" for p in yes_proba]

    result = pd.DataFrame(
        {
            "predicted_subscribe": labels,
            "yes_probability": yes_proba,
        }
    )
    if ID_COLUMN in df.columns:
        result.insert(0, ID_COLUMN, df[ID_COLUMN].values)
    return result
