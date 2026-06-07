"""Streamlit entrypoint for banksys."""

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

import streamlit as st  # noqa: E402

from src.ui.analysis_page import render_analysis_page  # noqa: E402
from src.ui.predict_page import render_predict_page  # noqa: E402

st.set_page_config(page_title="banksys", page_icon="🏦", layout="wide")
st.title("banksys · 银行营销数据分析与认购预测")

page = st.sidebar.radio("导航", ["数据分析", "在线预测"], index=0)

if page == "数据分析":
    render_analysis_page()
else:
    render_predict_page()
