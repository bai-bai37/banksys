"""Tests for configuration constants."""

from src.config import FEATURE_COLUMNS, TARGET_COLUMN, TRAIN_CSV


def test_train_csv_path_exists():
    assert TRAIN_CSV.exists()


def test_feature_columns_include_target_separately():
    assert TARGET_COLUMN not in FEATURE_COLUMNS
    assert len(FEATURE_COLUMNS) == 20
