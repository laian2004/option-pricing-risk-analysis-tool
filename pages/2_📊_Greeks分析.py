"""Greeks 敏感度分析页面"""

import streamlit as st
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from src.models.greeks import delta, gamma, theta, vega, rho
from src.ui import inject_theme

st.set_page_config(page_title="Greeks 分析", page_icon="📊", layout="wide")
inject_theme()
st.title("📊 Greeks 敏感度分析")

# 参数
col1, col2, col3, col4, col5 = st.columns(5)
S = col1.number_input("标的价格 S", value=100.0, min_value=0.01, step=1.0)
K = col2.number_input("行权价 K", value=100.0, min_value=0.01, step=1.0)
r = col3.number_input("利率 r", value=0.05, min_value=0.0, step=0.01, format="%.4f")
sigma = col4.number_input("波动率 σ", value=0.2, min_value=0.01, step=0.01, format="%.4f")
T = col5.number_input("到期时间 T", value=1.0, min_value=0.01, step=0.1)

greek_funcs = {
    "Delta": lambda s, k, r_, sig, t, ot: delta(s, k, r_, sig, t, ot),
    "Gamma": lambda s, k, r_, sig, t, ot: gamma(s, k, r_, sig, t),
    "Theta": lambda s, k, r_, sig, t, ot: theta(s, k, r_, sig, t, ot),
    "Vega": lambda s, k, r_, sig, t, ot: vega(s, k, r_, sig, t),
    "Rho": lambda s, k, r_, sig, t, ot: rho(s, k, r_, sig, t, ot),
}

# Greeks vs 标的价格
st.subheader("Greeks 随标的价格变化")
S_range = np.linspace(max(S * 0.5, 1), S * 1.5, 200)

fig = make_subplots(rows=2, cols=3, subplot_titles=list(greek_funcs.keys()) + [""])
positions = [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2)]

for (name, func), (row, col) in zip(greek_funcs.items(), positions):
    call_vals = [func(s, K, r, sigma, T, "call") for s in S_range]
    put_vals = [func(s, K, r, sigma, T, "put") for s in S_range]
    fig.add_trace(go.Scatter(x=S_range, y=call_vals, name=f"{name} Call", line=dict(color="blue")), row=row, col=col)
    fig.add_trace(go.Scatter(x=S_range, y=put_vals, name=f"{name} Put", line=dict(color="red", dash="dash")), row=row, col=col)

fig.update_layout(height=600, showlegend=False)
st.plotly_chart(fig, use_container_width=True)

# Greeks vs 到期时间
st.subheader("Greeks 随到期时间变化")
T_range = np.linspace(0.01, 2.0, 200)

fig2 = make_subplots(rows=2, cols=3, subplot_titles=list(greek_funcs.keys()) + [""])

for (name, func), (row, col) in zip(greek_funcs.items(), positions):
    call_vals = [func(S, K, r, sigma, t, "call") for t in T_range]
    put_vals = [func(S, K, r, sigma, t, "put") for t in T_range]
    fig2.add_trace(go.Scatter(x=T_range, y=call_vals, name=f"{name} Call", line=dict(color="blue")), row=row, col=col)
    fig2.add_trace(go.Scatter(x=T_range, y=put_vals, name=f"{name} Put", line=dict(color="red", dash="dash")), row=row, col=col)

fig2.update_layout(height=600, showlegend=False)
st.plotly_chart(fig2, use_container_width=True)

# Greeks vs 波动率
st.subheader("Greeks 随波动率变化")
sig_range = np.linspace(0.05, 1.0, 200)

fig3 = make_subplots(rows=2, cols=3, subplot_titles=list(greek_funcs.keys()) + [""])

for (name, func), (row, col) in zip(greek_funcs.items(), positions):
    call_vals = [func(S, K, r, sig, T, "call") for sig in sig_range]
    put_vals = [func(S, K, r, sig, T, "put") for sig in sig_range]
    fig3.add_trace(go.Scatter(x=sig_range, y=call_vals, name=f"{name} Call", line=dict(color="blue")), row=row, col=col)
    fig3.add_trace(go.Scatter(x=sig_range, y=put_vals, name=f"{name} Put", line=dict(color="red", dash="dash")), row=row, col=col)

fig3.update_layout(height=600, showlegend=False)
st.plotly_chart(fig3, use_container_width=True)
