"""Tests for subscribe insight charts."""

import pandas as pd
import pytest

from src.analysis.subscribe_insights import (
    numeric_subscribe_correlation,
    numeric_summary_by_subscribe,
    subscribe_counts,
)


def _sample() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "age": [30, 40, 35, 50],
            "duration": [100, 200, 150, 300],
            "campaign": [1, 2, 1, 3],
            "pdays": [999, 999, 10, 999],
            "previous": [0, 1, 0, 2],
            "emp_var_rate": [1.0, 1.1, 1.2, 1.0],
            "cons_price_index": [90.0, 91.0, 92.0, 93.0],
            "cons_conf_index": [-40.0, -39.0, -38.0, -37.0],
            "lending_rate3m": [3.0, 3.5, 4.0, 4.5],
            "nr_employed": [5000, 5100, 5200, 5300],
            "subscribe": ["no", "yes", "no", "yes"],
        }
    )


def test_subscribe_counts():
    counts = subscribe_counts(_sample())
    assert counts["count"].sum() == 4


def test_numeric_subscribe_correlation_sorted():
    corr = numeric_subscribe_correlation(_sample())
    assert "feature" in corr.columns
    assert len(corr) == 10


def test_numeric_summary_by_subscribe():
    summary = numeric_summary_by_subscribe(_sample(), "age")
    assert set(summary["subscribe"]) == {"no", "yes"}


def test_numeric_subscribe_correlation_missing_target():
    with pytest.raises(ValueError, match="Missing target"):
        numeric_subscribe_correlation(pd.DataFrame({"age": [1]}))
