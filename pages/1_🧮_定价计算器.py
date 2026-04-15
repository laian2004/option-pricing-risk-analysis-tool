"""定价计算器页面"""

import streamlit as st
import numpy as np
import plotly.graph_objects as go
from src.models.black_scholes import call_price, put_price, put_call_parity_check
from src.models.greeks import all_greeks
from src.models.monte_carlo import mc_european_option, simulate_gbm_paths
from src.ui import inject_theme

st.set_page_config(page_title="定价计算器", page_icon="🧮", layout="wide")
inject_theme()
st.title("🧮 期权定价计算器")

# 参数面板
col_param, col_result = st.columns([1, 2])

with col_param:
    st.subheader("参数设置")
    S = st.number_input("标的价格 (S)", value=100.0, min_value=0.01, step=1.0)
    K = st.number_input("行权价 (K)", value=100.0, min_value=0.01, step=1.0)
    r = st.number_input("无风险利率 (r)", value=0.05, min_value=0.0, max_value=1.0, step=0.01, format="%.4f")
    sigma = st.number_input("波动率 (σ)", value=0.2, min_value=0.01, max_value=5.0, step=0.01, format="%.4f")
    T = st.number_input("到期时间 (T, 年)", value=1.0, min_value=0.01, max_value=10.0, step=0.1)
    option_type = st.selectbox("期权类型", ["Call", "Put"])
    n_paths = st.select_slider("蒙特卡洛路径数", options=[10000, 50000, 100000, 500000], value=100000)

opt = option_type.lower()

with col_result:
    # BS 定价
    st.subheader("Black-Scholes 定价")
    bs_c = call_price(S, K, r, sigma, T)
    bs_p = put_price(S, K, r, sigma, T)

    c1, c2 = st.columns(2)
    c1.metric("Call 价格", f"${bs_c:.4f}")
    c2.metric("Put 价格", f"${bs_p:.4f}")

    # Greeks
    st.subheader("Greeks")
    greeks = all_greeks(S, K, r, sigma, T, opt)
    gcols = st.columns(5)
    for i, (name, val) in enumerate(greeks.items()):
        gcols[i].metric(name, f"{val:.6f}")

    # 蒙特卡洛
    st.subheader("蒙特卡洛定价")
    mc = mc_european_option(S, K, r, sigma, T, opt, n_paths=n_paths)
    mc1, mc2, mc3 = st.columns(3)
    mc1.metric("MC 价格", f"${mc['price']:.4f}")
    mc2.metric("标准误差", f"{mc['std_error']:.6f}")
    mc3.metric("95% 置信区间", f"[{mc['ci_95_lower']:.4f}, {mc['ci_95_upper']:.4f}]")

# Put-Call Parity
st.subheader("Put-Call Parity 验证")
parity = put_call_parity_check(S, K, r, sigma, T)
pc1, pc2, pc3 = st.columns(3)
pc1.metric("C - P", f"{parity['C - P']:.6f}")
pc2.metric("S - Ke^(-rT)", f"{parity['S - Ke^(-rT)']:.6f}")
pc3.metric("Parity 成立", "✅" if parity["parity_holds"] else "❌")

# 模拟路径图
st.subheader("蒙特卡洛模拟路径")
paths = simulate_gbm_paths(S, r, sigma, T, n_steps=252, n_paths=200, seed=42)
fig = go.Figure()
t_axis = np.linspace(0, T, paths.shape[1])
for i in range(min(100, paths.shape[0])):
    fig.add_trace(go.Scatter(x=t_axis, y=paths[i], mode="lines", opacity=0.3, showlegend=False,
                             line=dict(width=0.5)))
fig.add_hline(y=K, line_dash="dash", line_color="red", annotation_text=f"K={K}")
fig.update_layout(title="GBM 模拟路径", xaxis_title="时间 (年)", yaxis_title="价格", height=400)
st.plotly_chart(fig, use_container_width=True)
