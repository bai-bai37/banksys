"""Streamlit entrypoint for banksys."""

import streamlit as st

from src.ui.analysis_page import render_analysis_page
from src.ui.predict_page import render_predict_page

st.set_page_config(page_title="banksys", page_icon="🏦", layout="wide")
st.title("banksys · 银行营销数据分析与认购预测")

page = st.sidebar.radio("导航", ["数据分析", "在线预测"], index=0)

if page == "数据分析":
    render_analysis_page()
else:
    render_predict_page()
