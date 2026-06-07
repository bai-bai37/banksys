"""Tests for batch prediction without full training."""

from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd
import pytest

from src.config import FEATURE_COLUMNS, ID_COLUMN
from src.model.batch_predict import (
    BatchPredictionError,
    predict_batch_with_report,
    validate_batch_frame,
)


def test_validate_batch_frame_ok():
    row = {col: 1 for col in FEATURE_COLUMNS}
    row.update({"job": "admin.", "marital": "single", "education": "basic.9y"})
    df = pd.DataFrame([row])
    result = validate_batch_frame(df)
    assert list(result.columns) == FEATURE_COLUMNS


def test_predict_batch_with_report_mocked_model():
    raw = {col: 1.0 for col in FEATURE_COLUMNS}
    raw.update(
        {
            "job": "admin.",
            "marital": "single",
            "education": "basic.9y",
            "default": "no",
            "housing": "yes",
            "loan": "no",
            "contact": "cellular",
            "month": "may",
            "day_of_week": "mon",
            "poutcome": "nonexistent",
            "age": 30,
        }
    )
    df = pd.DataFrame([raw, raw])
    df.loc[1, "age"] = -1
    df[ID_COLUMN] = [101, 102]

    mock_model = MagicMock()
    mock_model.classes_ = np.array([0, 1])
    mock_model.predict_proba.return_value = np.array([[0.3, 0.7]])

    progress: list[tuple[int, int]] = []

    with patch("src.model.batch_predict.load_model", return_value=mock_model):
        with patch("src.model.batch_predict.load_threshold", return_value=0.4):
            result = predict_batch_with_report(
                df,
                model_path=__import__("pathlib").Path("unused.joblib"),
                chunk_size=1,
                progress_callback=lambda done, total: progress.append((done, total)),
            )

    assert len(result.predictions) == 1
    assert result.predictions.iloc[0]["predicted_subscribe"] == "yes"
    assert len(result.errors) == 1
    assert progress


def test_predict_batch_with_report_empty_file():
    with pytest.raises(BatchPredictionError, match="no rows"):
        predict_batch_with_report(pd.DataFrame())
