"""Streamlit analysis page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.analysis.charts import category_counts, subscribe_rate_by_category
from src.analysis.filters import apply_filters
from src.analysis.summary import compute_summary, numeric_describe
from src.config import CATEGORICAL_COLUMNS, NUMERIC_COLUMNS
from src.data.loader import load_train_data


@st.cache_data(show_spinner=False)
def _load_data() -> pd.DataFrame:
    return load_train_data()


def render_analysis_page() -> None:
    st.header("数据分析")
    st.caption("交互式探索银行营销训练数据")

    try:
        df = _load_data()
    except Exception as exc:  # noqa: BLE001 - surface load errors in UI
        st.error(f"无法加载数据: {exc}")
        return

    summary = compute_summary(df)
    col1, col2, col3 = st.columns(3)
    col1.metric("样本行数", summary["row_count"])
    col2.metric("字段数", summary["column_count"])
    col3.metric("认购率 (yes)", f"{summary['subscribe_yes_rate']:.1%}")

    st.subheader("筛选")
    filter_cols = st.columns(3)
    filters: dict = {}

    with filter_cols[0]:
        month_values = st.multiselect("月份 (month)", sorted(df["month"].unique()), default=[])
        if month_values:
            filters["month"] = month_values
    with filter_cols[1]:
        contact_values = st.multiselect(
            "联系方式 (contact)", sorted(df["contact"].unique()), default=[]
        )
        if contact_values:
            filters["contact"] = contact_values
    with filter_cols[2]:
        housing_values = st.multiselect(
            "住房贷款 (housing)", sorted(df["housing"].unique()), default=[]
        )
        if housing_values:
            filters["housing"] = housing_values

    filtered = apply_filters(df, filters)
    st.write(f"筛选后样本: **{len(filtered)}** 行")

    st.subheader("可视化")
    viz_col1, viz_col2 = st.columns(2)

    with viz_col1:
        cat_field = st.selectbox(
            "分类字段", CATEGORICAL_COLUMNS, index=CATEGORICAL_COLUMNS.index("job")
        )
        counts = category_counts(filtered, cat_field)
        st.bar_chart(counts, x="category", y="count")

    with viz_col2:
        num_field = st.selectbox("数值字段", NUMERIC_COLUMNS, index=NUMERIC_COLUMNS.index("age"))
        st.bar_chart(filtered[num_field], height=250)
        with st.expander(f"{num_field} 描述统计"):
            st.dataframe(numeric_describe(filtered, num_field))

    st.subheader("分类字段认购率")
    rate_field = st.selectbox(
        "按字段查看认购率",
        CATEGORICAL_COLUMNS,
        index=CATEGORICAL_COLUMNS.index("marital"),
        key="rate_field",
    )
    rates = subscribe_rate_by_category(filtered, rate_field)
    st.dataframe(rates, use_container_width=True)

    with st.expander("查看筛选后的数据预览"):
        st.dataframe(filtered.head(100), use_container_width=True)
