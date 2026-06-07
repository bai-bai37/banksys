"""Tests for analysis helpers."""

import pandas as pd

from src.analysis.charts import category_counts, subscribe_rate_by_category
from src.analysis.filters import apply_filters
from src.analysis.summary import compute_summary


def _sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "month": ["may", "may", "jun", "jun"],
            "contact": ["cellular", "telephone", "cellular", "cellular"],
            "housing": ["yes", "no", "yes", "no"],
            "job": ["admin.", "services", "admin.", "blue-collar"],
            "subscribe": ["yes", "no", "no", "yes"],
            "age": [30, 40, 35, 50],
        }
    )


def test_compute_summary_subscribe_rate():
    summary = compute_summary(_sample_df())
    assert summary["row_count"] == 4
    assert summary["subscribe_yes_rate"] == 0.5


def test_apply_filters_by_month():
    filtered = apply_filters(_sample_df(), {"month": ["may"]})
    assert len(filtered) == 2
    assert set(filtered["month"]) == {"may"}


def test_apply_filters_numeric_range():
    filtered = apply_filters(_sample_df(), {"age": (40, 50)})
    assert len(filtered) == 2


def test_category_counts():
    counts = category_counts(_sample_df(), "job")
    assert counts["count"].sum() == 4


def test_subscribe_rate_by_category():
    rates = subscribe_rate_by_category(_sample_df(), "housing")
    assert "subscribe_yes_rate" in rates.columns
