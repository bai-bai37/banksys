"""Streamlit prediction page."""

from __future__ import annotations

import streamlit as st

from src.config import CATEGORICAL_COLUMNS, FEATURE_COLUMNS, NUMERIC_COLUMNS
from src.data.loader import get_category_options, load_train_data
from src.model.predict import ModelNotFoundError, PredictionError, predict_subscribe


@st.cache_data(show_spinner=False)
def _category_options() -> dict[str, list[str]]:
    return get_category_options(load_train_data())


def _example_customer(options: dict[str, list[str]]) -> dict:
    return {
        "age": 39,
        "job": options["job"][0],
        "marital": options["marital"][0],
        "education": options["education"][0],
        "default": options["default"][0],
        "housing": options["housing"][0],
        "loan": options["loan"][0],
        "contact": options["contact"][0],
        "month": options["month"][0],
        "day_of_week": options["day_of_week"][0],
        "duration": 180,
        "campaign": 1,
        "pdays": 999,
        "previous": 0,
        "poutcome": options["poutcome"][0],
        "emp_var_rate": 1.1,
        "cons_price_index": 93.2,
        "cons_conf_index": -36.4,
        "lending_rate3m": 4.0,
        "nr_employed": 5000.0,
    }


def render_predict_page() -> None:
    st.header("在线预测")
    st.caption("输入客户特征,预测是否会认购定期存款")

    options = _category_options()
    if "example" not in st.session_state:
        st.session_state.example = _example_customer(options)

    if st.button("加载示例客户"):
        st.session_state.example = _example_customer(options)

    example = st.session_state.example
    with st.form("predict_form"):
        st.subheader("客户特征")
        cols = st.columns(3)
        form_values: dict = {}

        cat_fields = [c for c in FEATURE_COLUMNS if c in CATEGORICAL_COLUMNS]
        num_fields = [c for c in FEATURE_COLUMNS if c in NUMERIC_COLUMNS]

        for idx, field in enumerate(cat_fields):
            with cols[idx % 3]:
                choices = options.get(field, [])
                default = example.get(field, choices[0] if choices else "")
                index = choices.index(default) if default in choices else 0
                form_values[field] = st.selectbox(field, choices, index=index)

        st.markdown("---")
        num_cols = st.columns(3)
        for idx, field in enumerate(num_fields):
            with num_cols[idx % 3]:
                form_values[field] = st.number_input(field, value=float(example.get(field, 0.0)))

        submitted = st.form_submit_button("预测")

    if not submitted:
        return

    try:
        result = predict_subscribe(form_values)
    except ModelNotFoundError as exc:
        st.error(str(exc))
        st.info("请先运行: `python scripts/train_model.py`")
        return
    except PredictionError as exc:
        st.error(str(exc))
        return

    st.success(f"预测结果: **{result['label_display']}** ({result['label']})")
    st.metric("认购概率 (yes)", f"{result['yes_probability']:.1%}")
    st.progress(result["yes_probability"])
