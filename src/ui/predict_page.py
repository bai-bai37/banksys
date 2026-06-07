"""Streamlit prediction page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.config import CATEGORICAL_COLUMNS, FEATURE_COLUMNS, NUMERIC_COLUMNS
from src.data.loader import get_category_options, load_train_data
from src.model.batch_predict import BatchPredictionError, predict_batch
from src.model.predict import ModelNotFoundError, PredictionError, load_threshold, predict_subscribe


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


def _render_single_predict(options: dict[str, list[str]]) -> None:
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
    st.caption(f"决策阈值: {result['decision_threshold']:.2f}")
    st.progress(result["yes_probability"])


def _render_batch_predict() -> None:
    st.subheader("批量预测")
    st.caption("上传含特征列的 CSV(如 data/test.csv),输出预测结果")

    uploaded = st.file_uploader("选择 CSV 文件", type=["csv"])
    if uploaded is None:
        st.info("可试用项目内 `data/test.csv`")
        return

    try:
        raw_df = pd.read_csv(uploaded)
        results = predict_batch(raw_df)
    except ModelNotFoundError as exc:
        st.error(str(exc))
        st.info("请先运行: `python scripts/train_model.py`")
        return
    except BatchPredictionError as exc:
        st.error(str(exc))
        return

    threshold = load_threshold()
    yes_count = int((results["predicted_subscribe"] == "yes").sum())
    st.metric("预测认购 (yes)", f"{yes_count} / {len(results)}")
    st.caption(f"决策阈值: {threshold:.2f}")
    st.dataframe(results.head(100), use_container_width=True)

    csv_bytes = results.to_csv(index=False).encode("utf-8")
    st.download_button(
        "下载预测结果 CSV",
        data=csv_bytes,
        file_name="predictions.csv",
        mime="text/csv",
    )


def render_predict_page() -> None:
    st.header("在线预测")
    st.caption("单条预测或批量上传 CSV")

    options = _category_options()
    tab_single, tab_batch = st.tabs(["单条预测", "批量预测"])

    with tab_single:
        _render_single_predict(options)
    with tab_batch:
        _render_batch_predict()
