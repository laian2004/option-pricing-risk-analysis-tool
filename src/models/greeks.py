"""Greeks 计算：Delta, Gamma, Theta, Vega, Rho"""

import numpy as np
from scipy.stats import norm
from src.models.black_scholes import d1, d2


def delta(S: float, K: float, r: float, sigma: float, T: float, option_type: str = "call") -> float:
    """Delta: 期权价格对标的价格的一阶导数"""
    if T <= 0:
        if option_type.lower() == "call":
            return 1.0 if S > K else 0.0
        return -1.0 if S < K else 0.0
    _d1 = d1(S, K, r, sigma, T)
    if option_type.lower() == "call":
        return norm.cdf(_d1)
    return norm.cdf(_d1) - 1


def gamma(S: float, K: float, r: float, sigma: float, T: float) -> float:
    """Gamma: Delta 对标的价格的一阶导数（Call/Put 相同）"""
    if T <= 0:
        return 0.0
    _d1 = d1(S, K, r, sigma, T)
    return norm.pdf(_d1) / (S * sigma * np.sqrt(T))


def theta(S: float, K: float, r: float, sigma: float, T: float, option_type: str = "call") -> float:
    """Theta: 期权价格对时间的导数（每日）"""
    if T <= 0:
        return 0.0
    _d1 = d1(S, K, r, sigma, T)
    _d2 = d2(S, K, r, sigma, T)
    common = -(S * norm.pdf(_d1) * sigma) / (2 * np.sqrt(T))
    if option_type.lower() == "call":
        result = common - r * K * np.exp(-r * T) * norm.cdf(_d2)
    else:
        result = common + r * K * np.exp(-r * T) * norm.cdf(-_d2)
    return result / 365  # 转换为每日


def vega(S: float, K: float, r: float, sigma: float, T: float) -> float:
    """Vega: 期权价格对波动率的导数（Call/Put 相同），per 1% change"""
    if T <= 0:
        return 0.0
    _d1 = d1(S, K, r, sigma, T)
    return S * norm.pdf(_d1) * np.sqrt(T) / 100  # per 1%


def rho(S: float, K: float, r: float, sigma: float, T: float, option_type: str = "call") -> float:
    """Rho: 期权价格对利率的导数，per 1% change"""
    if T <= 0:
        return 0.0
    _d2 = d2(S, K, r, sigma, T)
    if option_type.lower() == "call":
        return K * T * np.exp(-r * T) * norm.cdf(_d2) / 100
    return -K * T * np.exp(-r * T) * norm.cdf(-_d2) / 100


def all_greeks(S: float, K: float, r: float, sigma: float, T: float, option_type: str = "call") -> dict:
    """计算所有 Greeks"""
    return {
        "Delta": round(delta(S, K, r, sigma, T, option_type), 6),
        "Gamma": round(gamma(S, K, r, sigma, T), 6),
        "Theta": round(theta(S, K, r, sigma, T, option_type), 6),
        "Vega": round(vega(S, K, r, sigma, T), 6),
        "Rho": round(rho(S, K, r, sigma, T, option_type), 6),
    }
