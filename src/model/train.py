"""Model training pipeline."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from src.config import (
    ARTIFACTS_DIR,
    CATEGORICAL_COLUMNS,
    FEATURE_COLUMNS,
    ID_COLUMN,
    METRICS_PATH,
    MODEL_PATH,
    NUMERIC_COLUMNS,
    RANDOM_SEED,
    TARGET_COLUMN,
)
from src.data.loader import load_train_data
from src.model.threshold import find_best_threshold


class TrainingError(Exception):
    """Raised when model training fails."""


def build_pipeline() -> Pipeline:
    """Create sklearn pipeline with preprocessing and classifier."""
    preprocessor = ColumnTransformer(
        transformers=[
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore"),
                CATEGORICAL_COLUMNS,
            ),
            ("num", "passthrough", NUMERIC_COLUMNS),
        ]
    )
    classifier = RandomForestClassifier(
        n_estimators=100,
        random_state=RANDOM_SEED,
        class_weight="balanced",
        n_jobs=-1,
    )
    return Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("classifier", classifier),
        ]
    )


def prepare_features(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Split dataframe into feature matrix X and target y."""
    features = df.drop(columns=[ID_COLUMN, TARGET_COLUMN], errors="ignore")
    missing = set(FEATURE_COLUMNS) - set(features.columns)
    if missing:
        raise TrainingError(f"Missing feature columns: {sorted(missing)}")

    x = features[FEATURE_COLUMNS].copy()
    y = df[TARGET_COLUMN].map({"yes": 1, "no": 0})
    if y.isna().any():
        raise TrainingError("Target column contains values other than yes/no")
    return x, y


def train_and_save(
    train_path: Path | None = None,
    model_path: Path = MODEL_PATH,
    metrics_path: Path = METRICS_PATH,
) -> dict[str, float]:
    """Train model on training CSV and persist artifacts."""
    df = load_train_data(train_path)
    x, y = prepare_features(df)

    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=0.2,
        random_state=RANDOM_SEED,
        stratify=y,
    )

    pipeline = build_pipeline()
    pipeline.fit(x_train, y_train)
    yes_proba = pipeline.predict_proba(x_test)[:, list(pipeline.classes_).index(1)]
    threshold, _ = find_best_threshold(y_test.to_numpy(), yes_proba)
    predictions = (yes_proba >= threshold).astype(int)

    metrics = {
        "accuracy": float(accuracy_score(y_test, predictions)),
        "f1_yes": float(f1_score(y_test, predictions, pos_label=1)),
        "f1_yes_default_threshold": float(
            f1_score(y_test, (yes_proba >= 0.5).astype(int), pos_label=1)
        ),
        "decision_threshold": threshold,
        "train_rows": float(len(x_train)),
        "test_rows": float(len(x_test)),
    }

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, model_path)
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


def load_metrics(metrics_path: Path = METRICS_PATH) -> dict[str, float]:
    """Load persisted training metrics."""
    if not metrics_path.exists():
        raise FileNotFoundError(f"Metrics file not found: {metrics_path}")
    return json.loads(metrics_path.read_text(encoding="utf-8"))
