"""隐含波动率计算"""

import numpy as np
from src.models.black_scholes import price as bs_price
from src.models.greeks import vega as bs_vega


def implied_volatility_newton(
    market_price: float, S: float, K: float, r: float, T: float,
    option_type: str = "call", initial_vol: float = 0.3,
    tol: float = 1e-8, max_iter: int = 100,
) -> float:
    """牛顿迭代法计算隐含波动率"""
    sigma = initial_vol

    for _ in range(max_iter):
        price_diff = bs_price(S, K, r, sigma, T, option_type) - market_price
        v = bs_vega(S, K, r, sigma, T) * 100  # vega 是 per 1%，还原

        if abs(v) < 1e-12:
            break
        sigma -= price_diff / v

        if sigma <= 0:
            sigma = 0.001

        if abs(price_diff) < tol:
            return sigma

    return sigma


def implied_volatility_bisection(
    market_price: float, S: float, K: float, r: float, T: float,
    option_type: str = "call", low: float = 0.001, high: float = 5.0,
    tol: float = 1e-8, max_iter: int = 200,
) -> float:
    """二分法计算隐含波动率（更稳健）"""
    for _ in range(max_iter):
        mid = (low + high) / 2
        mid_price = bs_price(S, K, r, mid, T, option_type)

        if abs(mid_price - market_price) < tol:
            return mid

        if mid_price > market_price:
            high = mid
        else:
            low = mid

    return (low + high) / 2


def implied_volatility(
    market_price: float, S: float, K: float, r: float, T: float,
    option_type: str = "call",
) -> float:
    """计算隐含波动率（先尝试牛顿法，失败则用二分法）"""
    # 边界检查
    if T <= 0:
        return 0.0

    intrinsic = max(S - K, 0) if option_type.lower() == "call" else max(K - S, 0)
    if market_price <= intrinsic:
        return 0.001

    try:
        iv = implied_volatility_newton(market_price, S, K, r, T, option_type)
        if 0.001 <= iv <= 5.0:
            # 验证收敛
            check = bs_price(S, K, r, iv, T, option_type)
            if abs(check - market_price) < 0.01:
                return iv
    except Exception:
        pass

    return implied_volatility_bisection(market_price, S, K, r, T, option_type)


def compute_iv_chain(
    options_df, S: float, r: float, T: float, option_type: str = "call",
    price_col: str = "lastPrice", strike_col: str = "strike",
) -> list:
    """批量计算期权链的隐含波动率"""
    results = []
    for _, row in options_df.iterrows():
        strike = row[strike_col]
        mkt_price = row[price_col]

        if mkt_price <= 0 or T <= 0:
            continue

        try:
            iv = implied_volatility(mkt_price, S, strike, r, T, option_type)
            results.append({
                "strike": strike,
                "market_price": mkt_price,
                "iv": round(iv, 6),
            })
        except Exception:
            continue

    return results
