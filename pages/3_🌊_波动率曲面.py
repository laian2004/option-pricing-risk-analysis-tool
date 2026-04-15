"""波动率曲面分析页面"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
from src.volatility.surface import compute_iv_surface, get_volatility_smile, get_term_structure
from src.ui import inject_theme

st.set_page_config(page_title="波动率曲面", page_icon="🌊", layout="wide")
inject_theme()
st.title("🌊 波动率曲面分析")

col1, col2, col3 = st.columns(3)
ticker = col1.text_input("股票代码", value="AAPL")
r = col2.number_input("无风险利率", value=0.05, min_value=0.0, step=0.01, format="%.4f")
option_type = col3.selectbox("期权类型", ["call", "put"])

if st.button("获取数据并计算", type="primary"):
    with st.spinner("正在获取期权数据并计算隐含波动率..."):
        try:
            spot, surface_df = compute_iv_surface(ticker, r=r, option_type=option_type)
            st.success(f"{ticker} 现价: ${spot:.2f} | 共计算 {len(surface_df)} 个数据点")

            if surface_df.empty:
                st.warning("未获取到有效的隐含波动率数据")
                st.stop()

            # 存入 session state
            st.session_state["surface_df"] = surface_df
            st.session_state["spot"] = spot
        except Exception as e:
            st.error(f"获取数据失败: {e}")
            st.stop()

if "surface_df" not in st.session_state:
    st.info("请输入股票代码并点击按钮获取数据")
    st.stop()

surface_df = st.session_state["surface_df"]
spot = st.session_state["spot"]

# 3D 波动率曲面
st.subheader("3D 波动率曲面")
fig_3d = go.Figure(data=[go.Scatter3d(
    x=surface_df["strike"],
    y=surface_df["T"],
    z=surface_df["iv"],
    mode="markers",
    marker=dict(size=3, color=surface_df["iv"], colorscale="Viridis", showscale=True,
                colorbar=dict(title="IV")),
)])
fig_3d.update_layout(
    scene=dict(xaxis_title="行权价", yaxis_title="到期时间 (年)", zaxis_title="隐含波动率"),
    height=500,
)
st.plotly_chart(fig_3d, use_container_width=True)

# 波动率微笑
st.subheader("波动率微笑")
expirations = sorted(surface_df["expiration"].unique())
selected_exp = st.selectbox("选择到期日", expirations)

smile = get_volatility_smile(surface_df, selected_exp)
if not smile.empty:
    fig_smile = go.Figure()
    fig_smile.add_trace(go.Scatter(x=smile["strike"], y=smile["iv"], mode="lines+markers", name="IV"))
    fig_smile.add_vline(x=spot, line_dash="dash", line_color="red", annotation_text=f"现价 {spot:.0f}")
    fig_smile.update_layout(xaxis_title="行权价", yaxis_title="隐含波动率", height=400)
    st.plotly_chart(fig_smile, use_container_width=True)

# 波动率期限结构
st.subheader("波动率期限结构")
atm_strike = round(spot)
term = get_term_structure(surface_df, atm_strike, tolerance=spot * 0.05)
if not term.empty:
    fig_term = go.Figure()
    fig_term.add_trace(go.Scatter(x=term["T"], y=term["iv"], mode="lines+markers", name="ATM IV"))
    fig_term.update_layout(xaxis_title="到期时间 (年)", yaxis_title="隐含波动率", height=400)
    st.plotly_chart(fig_term, use_container_width=True)

# 数据表
with st.expander("查看原始数据"):
    st.dataframe(surface_df, use_container_width=True)
