"""Tests for correlation analysis."""

import pandas as pd
import pytest

from src.analysis.correlation import numeric_correlation


def test_numeric_correlation_diagonal_is_one():
    df = pd.DataFrame({"age": [20, 30, 40], "duration": [100, 200, 300]})
    corr = numeric_correlation(df, columns=["age", "duration"])
    assert corr.loc["age", "age"] == pytest.approx(1.0)


def test_numeric_correlation_unknown_column():
    with pytest.raises(ValueError, match="Unknown columns"):
        numeric_correlation(pd.DataFrame({"age": [1]}), columns=["missing"])
