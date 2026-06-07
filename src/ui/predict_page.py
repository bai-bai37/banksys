"""Streamlit prediction page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.config import CATEGORICAL_COLUMNS, FEATURE_COLUMNS, NUMERIC_COLUMNS
from src.data.loader import get_category_options, load_train_data
from src.model.batch_predict import BatchPredictionError, predict_batch_with_report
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
    st.caption("上传含特征列的 CSV(如 data/test.csv),输出预测结果;非法行会单独报告")

    uploaded = st.file_uploader("选择 CSV 文件", type=["csv"])
    if uploaded is None:
        st.info("可试用项目内 `data/test.csv`")
        return

    try:
        raw_df = pd.read_csv(uploaded)
    except Exception as exc:  # noqa: BLE001 - invalid CSV in UI
        st.error(f"无法读取 CSV: {exc}")
        return

    progress = st.progress(0, text="准备批量预测...")
    status = st.empty()

    def on_progress(done: int, total: int) -> None:
        ratio = done / total if total else 1.0
        progress.progress(ratio, text=f"已处理 {done}/{total} 行")

    try:
        result = predict_batch_with_report(raw_df, chunk_size=500, progress_callback=on_progress)
    except ModelNotFoundError as exc:
        progress.empty()
        st.error(str(exc))
        st.info("请先运行: `python scripts/train_model.py`")
        return
    except BatchPredictionError as exc:
        progress.empty()
        st.error(str(exc))
        return

    progress.progress(1.0, text="批量预测完成")
    threshold = load_threshold()
    predictions = result.predictions
    errors = result.errors

    ok_count = len(predictions)
    err_count = len(errors)
    yes_count = int((predictions["predicted_subscribe"] == "yes").sum()) if ok_count else 0

    m1, m2, m3 = st.columns(3)
    m1.metric("成功预测", ok_count)
    m2.metric("错误行", err_count)
    m3.metric("预测认购 (yes)", yes_count)
    st.caption(f"决策阈值: {threshold:.2f}")

    if ok_count:
        st.markdown("**预测结果预览**")
        st.dataframe(predictions.head(100), use_container_width=True)
        st.download_button(
            "下载预测结果 CSV",
            data=predictions.to_csv(index=False).encode("utf-8"),
            file_name="predictions.csv",
            mime="text/csv",
        )

    if err_count:
        st.markdown("**错误行报告**")
        st.dataframe(errors, use_container_width=True)
        st.download_button(
            "下载错误行 CSV",
            data=errors.to_csv(index=False).encode("utf-8"),
            file_name="prediction_errors.csv",
            mime="text/csv",
            key="download_errors",
        )

    status.success(f"完成: 成功 {ok_count} 行, 错误 {err_count} 行")


def render_predict_page() -> None:
    st.header("在线预测")
    st.caption("单条预测或批量上传 CSV")

    options = _category_options()
    tab_single, tab_batch = st.tabs(["单条预测", "批量预测"])

    with tab_single:
        _render_single_predict(options)
    with tab_batch:
        _render_batch_predict()
