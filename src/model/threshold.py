"""Threshold tuning for imbalanced classification."""

from __future__ import annotations

import numpy as np
from sklearn.metrics import f1_score


def find_best_threshold(y_true, y_proba, step: float = 0.05) -> tuple[float, float]:
    """Search threshold that maximizes F1 for the positive class."""
    best_threshold = 0.5
    best_f1 = -1.0
    thresholds = np.arange(step, 1.0, step)
    for threshold in thresholds:
        predicted = (y_proba >= threshold).astype(int)
        score = f1_score(y_true, predicted, pos_label=1, zero_division=0)
        if score > best_f1:
            best_f1 = float(score)
            best_threshold = float(threshold)
    return best_threshold, best_f1
