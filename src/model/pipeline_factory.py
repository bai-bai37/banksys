"""Training pipeline with SMOTE and HistGradientBoosting."""

from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("SKLEARN_ENABLE_THREADPOOLCTL", "0")

from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.neighbors import NearestNeighbors
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from src.config import CATEGORICAL_COLUMNS, NUMERIC_COLUMNS, RANDOM_SEED

MODEL_NAME = "hist_gradient_boosting_smote"


def build_preprocessor() -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore"),
                CATEGORICAL_COLUMNS,
            ),
            ("num", "passthrough", NUMERIC_COLUMNS),
        ]
    )


def build_pipeline() -> Pipeline | ImbPipeline:
    """Create pipeline: preprocess -> SMOTE -> HistGradientBoosting."""
    return ImbPipeline(
        steps=[
            ("preprocessor", build_preprocessor()),
            (
                "smote",
                SMOTE(
                    random_state=RANDOM_SEED,
                    k_neighbors=NearestNeighbors(n_neighbors=6, algorithm="brute"),
                ),
            ),
            (
                "classifier",
                HistGradientBoostingClassifier(
                    random_state=RANDOM_SEED,
                    max_iter=200,
                    learning_rate=0.08,
                ),
            ),
        ],
        memory=None,
    )
