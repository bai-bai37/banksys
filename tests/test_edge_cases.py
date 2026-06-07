"""Additional tests for edge cases and coverage."""

import pytest

from src.analysis.charts import category_counts, subscribe_rate_by_category
from src.analysis.summary import compute_summary, numeric_describe
from src.model.pipeline_factory import build_pipeline
from src.model.predict import PredictionError, validate_input
from src.model.train import TrainingError, load_metrics, prepare_features


def test_compute_summary_empty_dataframe():
    import pandas as pd

    summary = compute_summary(pd.DataFrame())
    assert summary["row_count"] == 0


def test_numeric_describe_unknown_column():
    import pandas as pd

    with pytest.raises(ValueError, match="Unknown column"):
        numeric_describe(pd.DataFrame({"a": [1]}), "missing")


def test_category_counts_unknown_column():
    import pandas as pd

    with pytest.raises(ValueError, match="Unknown column"):
        category_counts(pd.DataFrame({"a": [1]}), "missing")


def test_subscribe_rate_missing_target():
    import pandas as pd

    with pytest.raises(ValueError, match="Missing target"):
        subscribe_rate_by_category(pd.DataFrame({"job": ["a"]}), "job")


def test_validate_input_rejects_bad_numeric(valid_customer_input):
    payload = dict(valid_customer_input)
    payload["duration"] = "abc"
    with pytest.raises(PredictionError, match="numeric"):
        validate_input(payload)


def test_validate_input_rejects_negative_duration(valid_customer_input):
    payload = dict(valid_customer_input)
    payload["duration"] = -1
    with pytest.raises(PredictionError, match="negative"):
        validate_input(payload)


def test_build_pipeline_has_three_steps():
    pipeline = build_pipeline()
    assert len(pipeline.steps) == 3


def test_prepare_features_missing_target_values():
    from src.data.loader import load_train_data

    df = load_train_data().head(10).copy()
    df.loc[0, "subscribe"] = "maybe"
    with pytest.raises(TrainingError, match="yes/no"):
        prepare_features(df)


def test_load_metrics_missing_file(work_dir):
    with pytest.raises(FileNotFoundError):
        load_metrics(work_dir / "nope.json")
