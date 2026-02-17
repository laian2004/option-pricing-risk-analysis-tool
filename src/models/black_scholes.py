"""Black-Scholes 期权定价模型"""

import numpy as np
from scipy.stats import norm


def d1(S: float, K: float, r: float, sigma: float, T: float) -> float:
    """计算 d1 参数"""
    if T <= 0:
        return 0.0
    return (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))


def d2(S: float, K: float, r: float, sigma: float, T: float) -> float:
    """计算 d2 参数"""
    if T <= 0:
        return 0.0
    return d1(S, K, r, sigma, T) - sigma * np.sqrt(T)


def call_price(S: float, K: float, r: float, sigma: float, T: float) -> float:
    """欧式看涨期权价格

    Args:
        S: 标的资产价格
        K: 行权价
        r: 无风险利率（年化）
        sigma: 波动率（年化）
        T: 到期时间（年）
    """
    if T <= 0:
        return max(S - K, 0.0)
    _d1 = d1(S, K, r, sigma, T)
    _d2 = _d1 - sigma * np.sqrt(T)
    return S * norm.cdf(_d1) - K * np.exp(-r * T) * norm.cdf(_d2)


def put_price(S: float, K: float, r: float, sigma: float, T: float) -> float:
    """欧式看跌期权价格"""
    if T <= 0:
        return max(K - S, 0.0)
    _d1 = d1(S, K, r, sigma, T)
    _d2 = _d1 - sigma * np.sqrt(T)
    return K * np.exp(-r * T) * norm.cdf(-_d2) - S * norm.cdf(-_d1)


def price(S: float, K: float, r: float, sigma: float, T: float, option_type: str = "call") -> float:
    """统一定价接口"""
    if option_type.lower() == "call":
        return call_price(S, K, r, sigma, T)
    return put_price(S, K, r, sigma, T)


def put_call_parity_check(S: float, K: float, r: float, sigma: float, T: float) -> dict:
    """Put-Call Parity 验证: C - P = S - K*exp(-rT)"""
    c = call_price(S, K, r, sigma, T)
    p = put_price(S, K, r, sigma, T)
    lhs = c - p
    rhs = S - K * np.exp(-r * T)
    return {
        "call": round(c, 6),
        "put": round(p, 6),
        "C - P": round(lhs, 6),
        "S - Ke^(-rT)": round(rhs, 6),
        "difference": round(abs(lhs - rhs), 10),
        "parity_holds": abs(lhs - rhs) < 1e-8,
    }
