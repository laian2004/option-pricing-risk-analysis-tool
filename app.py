"""期权定价与风险分析工具 - 主页"""

import streamlit as st
from src.ui import inject_theme, render_hero

st.set_page_config(page_title="期权定价与风险分析工具", page_icon="📈", layout="wide")
inject_theme()
render_hero(
    "📈 期权定价与风险分析工具",
    "从解析定价到策略收益分析，覆盖期权研究与风险评估的全流程。",
    ["Black-Scholes", "Monte Carlo", "Greeks", "Vol Surface"],
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("核心模型", "Black-Scholes")
c2.metric("模拟引擎", "Monte Carlo")
c3.metric("策略库", "7+")
c4.metric("可视化", "Plotly")

st.markdown(
    """
### 功能模块

- **🧮 定价计算器**：Black-Scholes 解析定价 + 蒙特卡洛模拟定价
- **📊 Greeks 分析**：五个 Greeks 的敏感度分析与可视化
- **🌊 波动率曲面**：真实市场数据隐含波动率曲面与微笑曲线
- **📋 策略分析**：常见期权策略的收益图与盈亏分析

### 使用说明

从左侧导航栏选择功能模块开始分析。

### 数学模型

**Black-Scholes 公式：**

$$C = S \\cdot N(d_1) - K e^{-rT} \\cdot N(d_2)$$

$$P = K e^{-rT} \\cdot N(-d_2) - S \\cdot N(-d_1)$$

其中：

$$d_1 = \\frac{\\ln(S/K) + (r + \\sigma^2/2)T}{\\sigma\\sqrt{T}}, \\quad d_2 = d_1 - \\sigma\\sqrt{T}$$
"""
)
