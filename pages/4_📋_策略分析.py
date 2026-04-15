"""策略收益分析页面"""

import streamlit as st
import numpy as np
import plotly.graph_objects as go
from src.strategies import (
    strategy_payoff, strategy_metrics,
    bull_call_spread, bear_put_spread, straddle, strangle,
    butterfly_spread, iron_condor,
)
from src.models.black_scholes import call_price, put_price
from src.ui import inject_theme

st.set_page_config(page_title="策略分析", page_icon="📋", layout="wide")
inject_theme()
st.title("📋 期权策略收益分析")

strategy_name = st.selectbox("选择策略", [
    "自定义组合", "Bull Call Spread", "Bear Put Spread",
    "Straddle", "Strangle", "Butterfly Spread", "Iron Condor",
])

st.subheader("基础参数")
pc1, pc2, pc3, pc4 = st.columns(4)
S = pc1.number_input("标的价格", value=100.0, min_value=0.01, step=1.0)
r = pc2.number_input("无风险利率", value=0.05, step=0.01, format="%.4f")
sigma = pc3.number_input("波动率", value=0.2, step=0.01, format="%.4f")
T = pc4.number_input("到期时间(年)", value=0.5, step=0.1)

S_range = np.linspace(max(S * 0.5, 1), S * 1.5, 500)

if strategy_name == "Bull Call Spread":
    st.subheader("Bull Call Spread 参数")
    c1, c2 = st.columns(2)
    K_low = c1.number_input("低行权价", value=95.0, step=1.0)
    K_high = c2.number_input("高行权价", value=105.0, step=1.0)
    p_low = call_price(S, K_low, r, sigma, T)
    p_high = call_price(S, K_high, r, sigma, T)
    st.caption(f"买入 Call K={K_low} (权利金 ${p_low:.2f}) + 卖出 Call K={K_high} (权利金 ${p_high:.2f})")
    payoff, legs = bull_call_spread(S_range, K_low, K_high, p_low, p_high)

elif strategy_name == "Bear Put Spread":
    st.subheader("Bear Put Spread 参数")
    c1, c2 = st.columns(2)
    K_low = c1.number_input("低行权价", value=95.0, step=1.0)
    K_high = c2.number_input("高行权价", value=105.0, step=1.0)
    p_low = put_price(S, K_low, r, sigma, T)
    p_high = put_price(S, K_high, r, sigma, T)
    st.caption(f"买入 Put K={K_high} (${p_high:.2f}) + 卖出 Put K={K_low} (${p_low:.2f})")
    payoff, legs = bear_put_spread(S_range, K_low, K_high, p_low, p_high)

elif strategy_name == "Straddle":
    st.subheader("Straddle 参数")
    K = st.number_input("行权价", value=100.0, step=1.0)
    pos = st.radio("方向", ["long", "short"], horizontal=True)
    cp = call_price(S, K, r, sigma, T)
    pp = put_price(S, K, r, sigma, T)
    st.caption(f"Call 权利金: ${cp:.2f} | Put 权利金: ${pp:.2f} | 总成本: ${cp+pp:.2f}")
    payoff, legs = straddle(S_range, K, cp, pp, pos)

elif strategy_name == "Strangle":
    st.subheader("Strangle 参数")
    c1, c2 = st.columns(2)
    K_put = c1.number_input("Put 行权价", value=95.0, step=1.0)
    K_call = c2.number_input("Call 行权价", value=105.0, step=1.0)
    pos = st.radio("方向", ["long", "short"], horizontal=True)
    cp = call_price(S, K_call, r, sigma, T)
    pp = put_price(S, K_put, r, sigma, T)
    payoff, legs = strangle(S_range, K_put, K_call, pp, cp, pos)

elif strategy_name == "Butterfly Spread":
    st.subheader("Butterfly Spread 参数")
    c1, c2, c3 = st.columns(3)
    K1 = c1.number_input("低行权价", value=90.0, step=1.0)
    K2 = c2.number_input("中行权价", value=100.0, step=1.0)
    K3 = c3.number_input("高行权价", value=110.0, step=1.0)
    p1 = call_price(S, K1, r, sigma, T)
    p2 = call_price(S, K2, r, sigma, T)
    p3 = call_price(S, K3, r, sigma, T)
    payoff, legs = butterfly_spread(S_range, K1, K2, K3, p1, p2, p3)

elif strategy_name == "Iron Condor":
    st.subheader("Iron Condor 参数")
    c1, c2, c3, c4 = st.columns(4)
    K1 = c1.number_input("Buy Put K", value=85.0, step=1.0)
    K2 = c2.number_input("Sell Put K", value=95.0, step=1.0)
    K3 = c3.number_input("Sell Call K", value=105.0, step=1.0)
    K4 = c4.number_input("Buy Call K", value=115.0, step=1.0)
    p1 = put_price(S, K1, r, sigma, T)
    p2 = put_price(S, K2, r, sigma, T)
    p3 = call_price(S, K3, r, sigma, T)
    p4 = call_price(S, K4, r, sigma, T)
    payoff, legs = iron_condor(S_range, K1, K2, K3, K4, p1, p2, p3, p4)

else:  # 自定义组合
    st.subheader("自定义期权组合")
    n_legs = st.number_input("腿数", value=2, min_value=1, max_value=6, step=1)
    legs = []
    for i in range(n_legs):
        st.markdown(f"**第 {i+1} 腿**")
        lc1, lc2, lc3, lc4 = st.columns(4)
        leg_K = lc1.number_input(f"行权价 #{i+1}", value=100.0, step=1.0, key=f"k_{i}")
        leg_type = lc2.selectbox(f"类型 #{i+1}", ["call", "put"], key=f"t_{i}")
        leg_pos = lc3.selectbox(f"方向 #{i+1}", ["long", "short"], key=f"p_{i}")
        leg_qty = lc4.number_input(f"数量 #{i+1}", value=1, min_value=1, step=1, key=f"q_{i}")
        if leg_type == "call":
            prem = call_price(S, leg_K, r, sigma, T)
        else:
            prem = put_price(S, leg_K, r, sigma, T)
        legs.append({"K": leg_K, "premium": prem, "option_type": leg_type, "position": leg_pos, "quantity": leg_qty})
    payoff = strategy_payoff(S_range, legs)

# 收益图
st.subheader("到期收益图")
metrics = strategy_metrics(S_range, payoff)

fig = go.Figure()
fig.add_trace(go.Scatter(x=S_range, y=payoff, mode="lines", name="收益", line=dict(color="blue", width=2)))
fig.add_hline(y=0, line_dash="dash", line_color="gray")
fig.add_vline(x=S, line_dash="dot", line_color="green", annotation_text=f"现价 {S}")
for be in metrics["breakevens"]:
    fig.add_vline(x=be, line_dash="dash", line_color="orange", annotation_text=f"盈亏平衡 {be}")

# 填充盈亏区域
fig.add_trace(go.Scatter(x=S_range, y=np.maximum(payoff, 0), fill="tozeroy",
                         fillcolor="rgba(0,176,80,0.15)", line=dict(width=0), showlegend=False))
fig.add_trace(go.Scatter(x=S_range, y=np.minimum(payoff, 0), fill="tozeroy",
                         fillcolor="rgba(255,0,0,0.15)", line=dict(width=0), showlegend=False))

fig.update_layout(xaxis_title="标的价格", yaxis_title="收益", height=450)
st.plotly_chart(fig, use_container_width=True)

# 策略指标
st.subheader("策略指标")
mc1, mc2, mc3 = st.columns(3)
mc1.metric("最大盈利", f"${metrics['max_profit']:.2f}" + (" (无限)" if metrics["max_profit_unlimited"] else ""))
mc2.metric("最大亏损", f"${metrics['max_loss']:.2f}" + (" (无限)" if metrics["max_loss_unlimited"] else ""))
mc3.metric("盈亏平衡点", ", ".join([f"${b}" for b in metrics["breakevens"]]) if metrics["breakevens"] else "无")
