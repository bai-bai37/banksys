"""Tests for batch prediction."""

import pandas as pd
import pytest

from src.data.loader import load_train_data
from src.model.batch_predict import BatchPredictionError, predict_batch, predict_batch_with_report
from src.model.train import train_and_save

TRAIN_SAMPLE_ROWS = 3000


def test_predict_batch_returns_expected_columns(work_dir):
    sample = work_dir / "sample.csv"
    load_train_data().head(TRAIN_SAMPLE_ROWS).to_csv(sample, index=False)
    model_path = work_dir / "model.joblib"
    metrics_path = work_dir / "metrics.json"
    train_and_save(sample, model_path=model_path, metrics_path=metrics_path)

    batch_input = load_train_data().head(5).drop(columns=["subscribe"])
    results = predict_batch(batch_input, model_path=model_path, metrics_path=metrics_path)
    assert "predicted_subscribe" in results.columns
    assert "yes_probability" in results.columns
    assert len(results) == 5


def test_predict_batch_with_report_collects_errors(work_dir):
    sample = work_dir / "sample.csv"
    load_train_data().head(TRAIN_SAMPLE_ROWS).to_csv(sample, index=False)
    model_path = work_dir / "model.joblib"
    metrics_path = work_dir / "metrics.json"
    train_and_save(sample, model_path=model_path, metrics_path=metrics_path)

    batch_input = load_train_data().head(3).drop(columns=["subscribe"]).copy()
    batch_input.loc[0, "age"] = -5

    progress_calls: list[tuple[int, int]] = []

    def on_progress(done: int, total: int) -> None:
        progress_calls.append((done, total))

    result = predict_batch_with_report(
        batch_input,
        model_path=model_path,
        metrics_path=metrics_path,
        chunk_size=2,
        progress_callback=on_progress,
    )
    assert len(result.predictions) == 2
    assert len(result.errors) == 1
    assert result.errors.iloc[0]["row_index"] == 0
    assert progress_calls


def test_predict_batch_missing_columns():
    with pytest.raises(BatchPredictionError, match="Missing columns"):
        predict_batch(
            pd.DataFrame({"age": [30]}),
            model_path=__import__("pathlib").Path("missing.joblib"),
        )
