"""Streamlit analysis page."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from src.analysis.charts import category_counts, subscribe_rate_by_category
from src.analysis.correlation import numeric_correlation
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
    row1 = st.columns(3)
    row2 = st.columns(3)
    filters: dict = {}

    filter_fields = [
        ("month", row1[0]),
        ("contact", row1[1]),
        ("housing", row1[2]),
        ("job", row2[0]),
        ("marital", row2[1]),
        ("education", row2[2]),
    ]
    for field, container in filter_fields:
        with container:
            values = st.multiselect(
                f"{field}",
                sorted(df[field].astype(str).unique()),
                default=[],
                key=f"filter_{field}",
            )
            if values:
                filters[field] = values

    filtered = apply_filters(df, filters)
    st.write(f"筛选后样本: **{len(filtered)}** 行")

    st.subheader("数值字段相关性")
    corr = numeric_correlation(filtered)
    fig, ax = plt.subplots(figsize=(8, 6))
    im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr.columns)), corr.columns, rotation=45, ha="right")
    ax.set_yticks(range(len(corr.index)), corr.index)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    ax.set_title("Pearson Correlation")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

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
