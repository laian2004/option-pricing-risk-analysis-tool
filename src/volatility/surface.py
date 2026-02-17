"""波动率曲面分析"""

import numpy as np
import pandas as pd
import yfinance as yf
from datetime import datetime
from src.volatility.implied_vol import implied_volatility


def get_option_chain(ticker: str):
    """从 yfinance 获取期权链数据"""
    stock = yf.Ticker(ticker)
    history = stock.history(period="1d")
    if history.empty:
        raise ValueError(f"{ticker} 无法获取历史价格数据")
    spot = history["Close"].iloc[-1]
    if spot <= 0:
        raise ValueError(f"{ticker} 无效的现货价格: {spot}")
    expirations = stock.options

    if not expirations:
        raise ValueError(f"{ticker} 没有可用的期权数据")

    chains = []
    for exp in expirations:
        opt = stock.option_chain(exp)
        for opt_type, df in [("call", opt.calls), ("put", opt.puts)]:
            df = df.copy()
            df["expiration"] = exp
            df["option_type"] = opt_type
            chains.append(df)

    if not chains:
        raise ValueError(f"{ticker} 没有可用的期权数据")

    return spot, expirations, pd.concat(chains, ignore_index=True)


def compute_iv_surface(
    ticker: str, r: float = 0.05, option_type: str = "call",
):
    """计算波动率曲面数据"""
    spot, expirations, chain = get_option_chain(ticker)
    today = datetime.today()

    df = chain[chain["option_type"] == option_type].copy()
    results = []

    for _, row in df.iterrows():
        strike = row["strike"]
        mkt_price = row["lastPrice"]
        exp_date = datetime.strptime(row["expiration"], "%Y-%m-%d")
        T = (exp_date - today).days / 365

        if T <= 0 or mkt_price <= 0:
            continue

        # 过滤深度虚值期权
        moneyness = strike / spot
        if moneyness < 0.5 or moneyness > 2.0:
            continue

        try:
            iv = implied_volatility(mkt_price, spot, strike, r, T, option_type)
            if 0.01 < iv < 3.0:
                results.append({
                    "strike": strike,
                    "expiration": row["expiration"],
                    "T": round(T, 4),
                    "moneyness": round(moneyness, 4),
                    "market_price": mkt_price,
                    "iv": round(iv, 4),
                })
        except Exception:
            continue

    return spot, pd.DataFrame(results)


def get_volatility_smile(surface_df, expiration: str):
    """提取特定到期日的波动率微笑"""
    smile = surface_df[surface_df["expiration"] == expiration].copy()
    return smile.sort_values("strike")


def get_term_structure(surface_df, strike: float, tolerance: float = 5.0):
    """提取特定行权价附近的波动率期限结构"""
    mask = abs(surface_df["strike"] - strike) <= tolerance
    term = surface_df[mask].groupby("expiration").agg({"iv": "mean", "T": "first"}).reset_index()
    return term.sort_values("T")
