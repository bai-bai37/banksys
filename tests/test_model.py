"""Tests for model training and prediction."""

from __future__ import annotations

import pytest

from src.config import FEATURE_COLUMNS
from src.data.loader import load_train_data
from src.model.predict import (
    ModelNotFoundError,
    PredictionError,
    load_model,
    predict_subscribe,
    validate_input,
)
from src.model.train import prepare_features, train_and_save

TRAIN_SAMPLE_ROWS = 3000


def test_validate_input_rejects_negative_age(valid_customer_input):
    payload = dict(valid_customer_input)
    payload["age"] = -1
    with pytest.raises(PredictionError, match="age"):
        validate_input(payload)


def test_validate_input_requires_all_fields(valid_customer_input):
    payload = dict(valid_customer_input)
    del payload["job"]
    with pytest.raises(PredictionError, match="Missing fields"):
        validate_input(payload)


def test_prepare_features_shape():
    df = load_train_data().head(200)
    x, y = prepare_features(df)
    assert list(x.columns) == FEATURE_COLUMNS
    assert set(y.unique()).issubset({0, 1})


def test_train_and_save_creates_artifacts(work_dir):
    sample = work_dir / "sample.csv"
    load_train_data().head(TRAIN_SAMPLE_ROWS).to_csv(sample, index=False)
    model_path = work_dir / "model.joblib"
    metrics_path = work_dir / "metrics.json"

    metrics = train_and_save(sample, model_path=model_path, metrics_path=metrics_path)
    assert model_path.exists()
    assert metrics_path.exists()
    assert metrics["accuracy"] > 0.5
    assert metrics["f1_yes"] >= 0.0
    assert "decision_threshold" in metrics
    assert metrics.get("model_name") == "hist_gradient_boosting_smote"


def test_predict_subscribe_with_trained_model(work_dir, valid_customer_input):
    sample = work_dir / "sample.csv"
    load_train_data().head(TRAIN_SAMPLE_ROWS).to_csv(sample, index=False)
    model_path = work_dir / "model.joblib"
    metrics_path = work_dir / "metrics.json"
    train_and_save(sample, model_path=model_path, metrics_path=metrics_path)

    result = predict_subscribe(valid_customer_input, model_path=model_path)
    assert result["label"] in {"yes", "no"}
    assert 0.0 <= result["yes_probability"] <= 1.0
    assert result["label_display"] in {"会认购", "不会认购"}


def test_predict_subscribe_missing_model(work_dir):
    with pytest.raises(ModelNotFoundError):
        predict_subscribe(
            {
                "age": 39,
                "job": "admin.",
                "marital": "married",
                "education": "university.degree",
                "default": "no",
                "housing": "yes",
                "loan": "no",
                "contact": "cellular",
                "month": "may",
                "day_of_week": "mon",
                "duration": 150,
                "campaign": 1,
                "pdays": 999,
                "previous": 0,
                "poutcome": "nonexistent",
                "emp_var_rate": 1.1,
                "cons_price_index": 93.2,
                "cons_conf_index": -36.4,
                "lending_rate3m": 4.0,
                "nr_employed": 5000.0,
            },
            model_path=work_dir / "missing.joblib",
        )


def test_load_model_returns_pipeline(work_dir):
    sample = work_dir / "sample.csv"
    load_train_data().head(TRAIN_SAMPLE_ROWS).to_csv(sample, index=False)
    model_path = work_dir / "model.joblib"
    metrics_path = work_dir / "metrics.json"
    train_and_save(sample, model_path=model_path, metrics_path=metrics_path)

    model = load_model(model_path)
    assert hasattr(model, "predict_proba")
