"""Pytest configuration."""

from pathlib import Path

import pytest

TMP_ROOT = Path(__file__).resolve().parent.parent / ".pytest_tmp"


@pytest.fixture
def valid_customer_input() -> dict:
    return {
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
    }


@pytest.fixture
def work_dir(request) -> Path:
    path = TMP_ROOT / request.node.name
    path.mkdir(parents=True, exist_ok=True)
    return path
