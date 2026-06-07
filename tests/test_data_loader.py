"""Tests for data loading."""

import pandas as pd
import pytest

from src.data.loader import DataLoadError, get_category_options, load_train_data


def test_load_train_data_returns_expected_columns():
    df = load_train_data()
    assert "subscribe" in df.columns
    assert len(df) > 1000


def test_get_category_options_contains_job():
    df = load_train_data()
    options = get_category_options(df)
    assert "job" in options
    assert len(options["job"]) > 0


def test_load_train_data_missing_file(work_dir):
    missing = work_dir / "missing.csv"
    with pytest.raises(DataLoadError, match="not found"):
        load_train_data(missing)


def test_load_train_data_missing_columns(work_dir):
    bad = work_dir / "bad.csv"
    pd.DataFrame({"a": [1]}).to_csv(bad, index=False)
    with pytest.raises(DataLoadError, match="Missing columns"):
        load_train_data(bad)
