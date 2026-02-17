"""期权策略收益分析"""

import numpy as np
from typing import List, Dict


def single_leg_payoff(
    S_range: np.ndarray, K: float, premium: float,
    option_type: str = "call", position: str = "long",
) -> np.ndarray:
    """单腿期权到期收益"""
    if option_type.lower() == "call":
        payoff = np.maximum(S_range - K, 0)
    else:
        payoff = np.maximum(K - S_range, 0)

    if position.lower() == "long":
        return payoff - premium
    return premium - payoff


def strategy_payoff(S_range: np.ndarray, legs: List[Dict]) -> np.ndarray:
    """计算多腿组合策略的总收益

    Args:
        S_range: 标的价格范围
        legs: 每条腿的参数列表，每个 dict 包含:
            - K: 行权价
            - premium: 权利金
            - option_type: 'call' 或 'put'
            - position: 'long' 或 'short'
            - quantity: 数量（默认1）
    """
    total = np.zeros_like(S_range, dtype=float)
    for leg in legs:
        qty = leg.get("quantity", 1)
        pf = single_leg_payoff(
            S_range, leg["K"], leg["premium"],
            leg["option_type"], leg["position"],
        )
        total += pf * qty
    return total


def strategy_metrics(S_range: np.ndarray, payoff: np.ndarray) -> dict:
    """计算策略指标"""
    max_profit = float(payoff.max())
    max_loss = float(payoff.min())

    # 盈亏平衡点
    sign_changes = np.where(np.diff(np.sign(payoff)))[0]
    breakevens = []
    for idx in sign_changes:
        # 线性插值
        x1, x2 = S_range[idx], S_range[idx + 1]
        y1, y2 = payoff[idx], payoff[idx + 1]
        if y2 != y1:
            be = x1 - y1 * (x2 - x1) / (y2 - y1)
            breakevens.append(round(float(be), 2))

    return {
        "max_profit": round(max_profit, 2),
        "max_loss": round(max_loss, 2),
        "breakevens": breakevens,
        "max_profit_unlimited": max_profit == payoff[-1] or max_profit == payoff[0],
        "max_loss_unlimited": max_loss == payoff[-1] or max_loss == payoff[0],
    }


# 预定义常见策略
def bull_call_spread(S_range, K_low, K_high, premium_low, premium_high):
    legs = [
        {"K": K_low, "premium": premium_low, "option_type": "call", "position": "long"},
        {"K": K_high, "premium": premium_high, "option_type": "call", "position": "short"},
    ]
    return strategy_payoff(S_range, legs), legs


def bear_put_spread(S_range, K_low, K_high, premium_low, premium_high):
    legs = [
        {"K": K_high, "premium": premium_high, "option_type": "put", "position": "long"},
        {"K": K_low, "premium": premium_low, "option_type": "put", "position": "short"},
    ]
    return strategy_payoff(S_range, legs), legs


def straddle(S_range, K, call_premium, put_premium, position="long"):
    legs = [
        {"K": K, "premium": call_premium, "option_type": "call", "position": position},
        {"K": K, "premium": put_premium, "option_type": "put", "position": position},
    ]
    return strategy_payoff(S_range, legs), legs


def strangle(S_range, K_put, K_call, put_premium, call_premium, position="long"):
    legs = [
        {"K": K_call, "premium": call_premium, "option_type": "call", "position": position},
        {"K": K_put, "premium": put_premium, "option_type": "put", "position": position},
    ]
    return strategy_payoff(S_range, legs), legs


def butterfly_spread(S_range, K_low, K_mid, K_high, p_low, p_mid, p_high):
    legs = [
        {"K": K_low, "premium": p_low, "option_type": "call", "position": "long"},
        {"K": K_mid, "premium": p_mid, "option_type": "call", "position": "short", "quantity": 2},
        {"K": K_high, "premium": p_high, "option_type": "call", "position": "long"},
    ]
    return strategy_payoff(S_range, legs), legs


def iron_condor(S_range, K1, K2, K3, K4, p1, p2, p3, p4):
    """Iron Condor: sell put K2, buy put K1, sell call K3, buy call K4"""
    legs = [
        {"K": K1, "premium": p1, "option_type": "put", "position": "long"},
        {"K": K2, "premium": p2, "option_type": "put", "position": "short"},
        {"K": K3, "premium": p3, "option_type": "call", "position": "short"},
        {"K": K4, "premium": p4, "option_type": "call", "position": "long"},
    ]
    return strategy_payoff(S_range, legs), legs
