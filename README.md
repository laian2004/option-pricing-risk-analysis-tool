# 期权定价与风险分析工具

基于 Black-Scholes 模型的期权定价与风险分析 Web 应用，支持解析定价、蒙特卡洛模拟、Greeks 分析、波动率曲面和策略收益分析。

## 功能模块

- **定价计算器** — BS 解析定价 + 蒙特卡洛模拟，支持欧式/亚式/障碍期权
- **Greeks 分析** — Delta/Gamma/Theta/Vega/Rho 敏感度分析与交互式可视化
- **波动率曲面** — 从真实市场数据计算隐含波动率，3D 曲面 + 微笑曲线 + 期限结构
- **策略分析** — Bull/Bear Spread、Straddle、Strangle、Butterfly、Iron Condor 及自定义组合

## 项目结构

```
├── app.py                     # Streamlit 主入口
├── pages/
│   ├── 1_🧮_定价计算器.py
│   ├── 2_📊_Greeks分析.py
│   ├── 3_🌊_波动率曲面.py
│   └── 4_📋_策略分析.py
├── src/
│   ├── models/
│   │   ├── black_scholes.py   # BS 定价模型
│   │   ├── greeks.py          # Greeks 计算
│   │   └── monte_carlo.py     # 蒙特卡洛模拟
│   ├── volatility/
│   │   ├── implied_vol.py     # 隐含波动率
│   │   └── surface.py         # 波动率曲面
│   └── strategies.py          # 策略收益分析
├── tests/test_models.py       # 32 个单元测试
├── .streamlit/config.toml
├── Dockerfile
└── requirements.txt
```

## 快速开始

### 本地运行

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

访问 http://localhost:8501

### Docker 部署

```bash
docker build -t option-pricing .
docker run -p 8501:8501 option-pricing
```

### Streamlit Cloud 部署

1. 将项目推送到 GitHub
2. 访问 [share.streamlit.io](https://share.streamlit.io)
3. 选择仓库，主文件填 `app.py`
4. 点击 Deploy

## 数学模型

**Black-Scholes 公式：**

$$C = S \cdot N(d_1) - K e^{-rT} \cdot N(d_2)$$

$$d_1 = \frac{\ln(S/K) + (r + \sigma^2/2)T}{\sigma\sqrt{T}}, \quad d_2 = d_1 - \sigma\sqrt{T}$$

**蒙特卡洛模拟：** 基于几何布朗运动 $dS = \mu S dt + \sigma S dW_t$

**隐含波动率：** 牛顿迭代法 + 二分法从市场价格反推 σ

## 技术栈

- Streamlit（Web 框架）
- scipy / numpy（数值计算）
- plotly（交互式图表）
- yfinance（市场数据）

## 测试

```bash
pytest tests/ -v
```

32 个测试覆盖：BS 定价、Greeks、蒙特卡洛、隐含波动率、策略收益

## License

MIT