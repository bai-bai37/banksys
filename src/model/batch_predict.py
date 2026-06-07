"""Batch prediction for unlabeled CSV files."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from src.config import FEATURE_COLUMNS, ID_COLUMN, METRICS_PATH, MODEL_PATH
from src.model.predict import PredictionError, load_model, load_threshold, validate_input


class BatchPredictionError(PredictionError):
    """Raised when batch prediction input is invalid."""


@dataclass
class BatchPredictionResult:
    """Predictions plus per-row validation errors."""

    predictions: pd.DataFrame
    errors: pd.DataFrame


def validate_batch_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure batch input contains required feature columns."""
    if df.empty:
        raise BatchPredictionError("Uploaded file has no rows")
    missing = [col for col in FEATURE_COLUMNS if col not in df.columns]
    if missing:
        raise BatchPredictionError(f"Missing columns: {', '.join(missing)}")
    return df[FEATURE_COLUMNS].copy()


def _row_input(row: pd.Series) -> dict:
    return {column: row[column] for column in FEATURE_COLUMNS}


def _error_record(index: int, row: pd.Series, message: str) -> dict:
    record = {"row_index": index, "error": message}
    if ID_COLUMN in row.index:
        record[ID_COLUMN] = row[ID_COLUMN]
    return record


def predict_batch_with_report(
    df: pd.DataFrame,
    model_path: Path = MODEL_PATH,
    metrics_path: Path = METRICS_PATH,
    chunk_size: int = 1000,
    progress_callback: Callable[[int, int], None] | None = None,
) -> BatchPredictionResult:
    """Predict valid rows and collect invalid rows without stopping."""
    if df.empty:
        raise BatchPredictionError("Uploaded file has no rows")
    missing = [col for col in FEATURE_COLUMNS if col not in df.columns]
    if missing:
        raise BatchPredictionError(f"Missing columns: {', '.join(missing)}")

    model = load_model(model_path)
    threshold = load_threshold(metrics_path)
    classes = list(model.classes_)
    if 1 not in classes:
        raise BatchPredictionError("Model does not expose positive class label 1")
    yes_index = classes.index(1)

    prediction_rows: list[dict] = []
    error_rows: list[dict] = []
    total = len(df)

    for start in range(0, total, chunk_size):
        chunk = df.iloc[start : start + chunk_size]
        valid_features: list[dict] = []
        valid_meta: list[dict] = []

        for index, row in chunk.iterrows():
            try:
                validated = validate_input(_row_input(row))
            except PredictionError as exc:
                error_rows.append(_error_record(int(index), row, str(exc)))
                continue

            valid_features.append(validated)
            meta = {"row_index": int(index)}
            if ID_COLUMN in row.index:
                meta[ID_COLUMN] = row[ID_COLUMN]
            valid_meta.append(meta)

        if valid_features:
            feature_frame = pd.DataFrame(valid_features)[FEATURE_COLUMNS]
            yes_proba = model.predict_proba(feature_frame)[:, yes_index]
            for meta, probability in zip(valid_meta, yes_proba, strict=True):
                label = "yes" if probability >= threshold else "no"
                prediction_rows.append(
                    {
                        **meta,
                        "predicted_subscribe": label,
                        "yes_probability": float(probability),
                    }
                )

        if progress_callback is not None:
            progress_callback(min(start + len(chunk), total), total)

    predictions = pd.DataFrame(prediction_rows)
    errors = pd.DataFrame(error_rows)
    return BatchPredictionResult(predictions=predictions, errors=errors)


def predict_batch(
    df: pd.DataFrame,
    model_path: Path = MODEL_PATH,
    metrics_path: Path = METRICS_PATH,
) -> pd.DataFrame:
    """Predict all rows; raises if any row is invalid."""
    result = predict_batch_with_report(df, model_path=model_path, metrics_path=metrics_path)
    if not result.errors.empty:
        first = result.errors.iloc[0]
        raise BatchPredictionError(f"Row {first['row_index']} invalid: {first['error']}")
    return result.predictions
