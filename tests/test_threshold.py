"""Tests for decision threshold tuning."""

import numpy as np

from src.model.threshold import find_best_threshold


def test_find_best_threshold_prefers_lower_bar_for_imbalanced_data():
    y_true = np.array([0, 0, 0, 0, 1, 1])
    y_proba = np.array([0.1, 0.2, 0.3, 0.4, 0.45, 0.8])
    threshold, f1 = find_best_threshold(y_true, y_proba, step=0.05)
    assert 0.05 <= threshold < 0.5
    assert f1 > 0
