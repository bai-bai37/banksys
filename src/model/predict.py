"""Model inference for subscription prediction."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd

from src.config import CATEGORICAL_COLUMNS, FEATURE_COLUMNS, METRICS_PATH, MODEL_PATH


class PredictionError(Exception):
    """Raised when input validation or inference fails."""


class ModelNotFoundError(PredictionError):
    """Raised when model artifact is missing."""


def load_model(model_path: Path = MODEL_PATH):
    """Load persisted sklearn pipeline."""
    if not model_path.exists():
        raise ModelNotFoundError(
            f"Model not found at {model_path}. Run: python scripts/train_model.py"
        )
    return joblib.load(model_path)


def load_threshold(metrics_path: Path = METRICS_PATH, default: float = 0.5) -> float:
    """Load tuned decision threshold from metrics artifact."""
    if not metrics_path.exists():
        return default
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    return float(metrics.get("decision_threshold", default))


def validate_input(raw: dict) -> dict:
    """Validate and coerce prediction input; raises PredictionError on invalid data."""
    missing = [col for col in FEATURE_COLUMNS if col not in raw]
    if missing:
        raise PredictionError(f"Missing fields: {', '.join(missing)}")

    validated: dict = {}
    for col in FEATURE_COLUMNS:
        value = raw[col]
        if value is None or (isinstance(value, str) and not value.strip()):
            raise PredictionError(f"Field '{col}' is required")

        if col in CATEGORICAL_COLUMNS:
            validated[col] = str(value).strip()
            continue

        try:
            numeric = float(value)
        except (TypeError, ValueError) as exc:
            raise PredictionError(f"Field '{col}' must be numeric") from exc

        if col == "age" and (numeric < 0 or numeric > 120):
            raise PredictionError("Field 'age' must be between 0 and 120")
        if col in {"duration", "campaign", "pdays", "previous"} and numeric < 0:
            raise PredictionError(f"Field '{col}' cannot be negative")

        validated[col] = numeric

    return validated


def predict_subscribe(
    raw: dict,
    model_path: Path = MODEL_PATH,
    metrics_path: Path = METRICS_PATH,
) -> dict:
    """Run prediction and return label plus positive-class probability."""
    validated = validate_input(raw)
    model = load_model(model_path)
    threshold = load_threshold(metrics_path)

    frame = pd.DataFrame([validated])[FEATURE_COLUMNS]
    proba = model.predict_proba(frame)[0]
    classes = list(model.classes_)
    if 1 not in classes:
        raise PredictionError("Model does not expose positive class label 1")

    yes_index = classes.index(1)
    yes_probability = float(proba[yes_index])
    label = "yes" if yes_probability >= threshold else "no"

    return {
        "label": label,
        "label_display": "会认购" if label == "yes" else "不会认购",
        "yes_probability": yes_probability,
        "no_probability": float(1.0 - yes_probability),
        "decision_threshold": threshold,
    }
