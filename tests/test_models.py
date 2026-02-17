"""期权定价模型完整单元测试"""

import numpy as np
import pytest
from src.models.black_scholes import call_price, put_price, put_call_parity_check
from src.models.greeks import delta, gamma, theta, vega, rho, all_greeks
from src.models.monte_carlo import mc_european_option, simulate_gbm_paths, mc_asian_option
from src.volatility.implied_vol import implied_volatility, implied_volatility_newton, implied_volatility_bisection
from src.strategies import (
    strategy_payoff, strategy_metrics, single_leg_payoff,
    bull_call_spread, straddle, butterfly_spread,
)

# 标准测试参数
S, K, r, sigma, T = 100.0, 100.0, 0.05, 0.2, 1.0


class TestBlackScholes:
    def test_call_price_known_value(self):
        """与教科书已知结果对比: S=100, K=100, r=5%, σ=20%, T=1"""
        c = call_price(S, K, r, sigma, T)
        assert abs(c - 10.4506) < 0.01  # 教科书近似值

    def test_put_price_known_value(self):
        p = put_price(S, K, r, sigma, T)
        assert abs(p - 5.5735) < 0.01

    def test_call_put_parity(self):
        result = put_call_parity_check(S, K, r, sigma, T)
        assert result["parity_holds"]

    def test_call_put_parity_various(self):
        """多组参数验证 parity"""
        for s in [80, 100, 120]:
            for k in [90, 100, 110]:
                result = put_call_parity_check(s, k, r, sigma, T)
                assert result["parity_holds"], f"Parity failed for S={s}, K={k}"

    def test_at_expiry_call(self):
        assert call_price(110, 100, r, sigma, 0) == 10.0
        assert call_price(90, 100, r, sigma, 0) == 0.0

    def test_at_expiry_put(self):
        assert put_price(90, 100, r, sigma, 0) == 10.0
        assert put_price(110, 100, r, sigma, 0) == 0.0

    def test_call_positive(self):
        assert call_price(S, K, r, sigma, T) > 0

    def test_deep_itm_call(self):
        """深度实值 Call 接近内在价值"""
        c = call_price(200, 100, r, sigma, T)
        assert c > 95  # 至少大于 S - K*e^(-rT)


class TestGreeks:
    def test_delta_call_range(self):
        d = delta(S, K, r, sigma, T, "call")
        assert 0 <= d <= 1

    def test_delta_put_range(self):
        d = delta(S, K, r, sigma, T, "put")
        assert -1 <= d <= 0

    def test_delta_call_put_relation(self):
        """Delta(Call) - Delta(Put) = 1"""
        dc = delta(S, K, r, sigma, T, "call")
        dp = delta(S, K, r, sigma, T, "put")
        assert abs((dc - dp) - 1.0) < 1e-6

    def test_gamma_positive(self):
        g = gamma(S, K, r, sigma, T)
        assert g > 0

    def test_gamma_numerical_check(self):
        """Gamma ≈ (Delta(S+h) - Delta(S-h)) / (2h)"""
        h = 0.01
        numerical = (delta(S + h, K, r, sigma, T, "call") - delta(S - h, K, r, sigma, T, "call")) / (2 * h)
        analytical = gamma(S, K, r, sigma, T)
        assert abs(numerical - analytical) < 0.001

    def test_vega_positive(self):
        v = vega(S, K, r, sigma, T)
        assert v > 0

    def test_theta_call_negative(self):
        """ATM Call 的 Theta 通常为负"""
        t = theta(S, K, r, sigma, T, "call")
        assert t < 0

    def test_all_greeks_returns_dict(self):
        g = all_greeks(S, K, r, sigma, T)
        assert set(g.keys()) == {"Delta", "Gamma", "Theta", "Vega", "Rho"}


class TestMonteCarlo:
    def test_mc_converges_to_bs_call(self):
        """蒙特卡洛定价应收敛到 BS 解析解"""
        bs = call_price(S, K, r, sigma, T)
        mc = mc_european_option(S, K, r, sigma, T, "call", n_paths=500000, seed=42)
        assert abs(mc["price"] - bs) < 0.15  # 允许小误差

    def test_mc_converges_to_bs_put(self):
        bs = put_price(S, K, r, sigma, T)
        mc = mc_european_option(S, K, r, sigma, T, "put", n_paths=500000, seed=42)
        assert abs(mc["price"] - bs) < 0.15

    def test_mc_confidence_interval(self):
        mc = mc_european_option(S, K, r, sigma, T, "call", n_paths=100000)
        assert mc["ci_95_lower"] < mc["price"] < mc["ci_95_upper"]

    def test_simulate_paths_shape(self):
        paths = simulate_gbm_paths(S, r, sigma, T, n_steps=100, n_paths=50)
        assert paths.shape == (50, 101)
        assert np.all(paths[:, 0] == S)

    def test_simulate_paths_positive(self):
        paths = simulate_gbm_paths(S, r, sigma, T, n_steps=252, n_paths=100)
        assert np.all(paths > 0)

    def test_asian_option_cheaper_than_european(self):
        """亚式期权通常比欧式便宜"""
        mc_eu = mc_european_option(S, K, r, sigma, T, "call", n_paths=50000, seed=42)
        mc_as = mc_asian_option(S, K, r, sigma, T, "call", n_paths=50000, seed=42)
        assert mc_as["price"] < mc_eu["price"] + 1.0  # 允许一定误差


class TestImpliedVolatility:
    def test_iv_roundtrip_call(self):
        """BS定价 -> IV反推 -> 应还原原始波动率"""
        mkt = call_price(S, K, r, sigma, T)
        iv = implied_volatility(mkt, S, K, r, T, "call")
        assert abs(iv - sigma) < 0.001

    def test_iv_roundtrip_put(self):
        mkt = put_price(S, K, r, sigma, T)
        iv = implied_volatility(mkt, S, K, r, T, "put")
        assert abs(iv - sigma) < 0.001

    def test_iv_newton(self):
        mkt = call_price(S, K, r, 0.3, T)
        iv = implied_volatility_newton(mkt, S, K, r, T, "call")
        assert abs(iv - 0.3) < 0.001

    def test_iv_bisection(self):
        mkt = call_price(S, K, r, 0.4, T)
        iv = implied_volatility_bisection(mkt, S, K, r, T, "call")
        assert abs(iv - 0.4) < 0.001

    def test_iv_various_sigmas(self):
        for sig in [0.1, 0.2, 0.3, 0.5, 0.8]:
            mkt = call_price(S, K, r, sig, T)
            iv = implied_volatility(mkt, S, K, r, T, "call")
            assert abs(iv - sig) < 0.005, f"Failed for sigma={sig}"


class TestStrategies:
    def test_single_leg_long_call(self):
        S_range = np.array([80, 90, 100, 110, 120], dtype=float)
        pf = single_leg_payoff(S_range, 100, 5, "call", "long")
        np.testing.assert_array_almost_equal(pf, [-5, -5, -5, 5, 15])

    def test_bull_call_spread_max_loss(self):
        S_range = np.linspace(50, 150, 500)
        payoff, _ = bull_call_spread(S_range, 95, 105, 8.0, 3.0)
        metrics = strategy_metrics(S_range, payoff)
        assert metrics["max_loss"] == pytest.approx(-5.0, abs=0.1)  # net debit

    def test_straddle_symmetric(self):
        S_range = np.linspace(50, 150, 500)
        payoff, _ = straddle(S_range, 100, 5, 5, "long")
        # 在 K=100 处收益最低
        idx_atm = np.argmin(np.abs(S_range - 100))
        assert payoff[idx_atm] == pytest.approx(-10.0, abs=0.5)

    def test_butterfly_max_profit_at_mid(self):
        S_range = np.linspace(50, 150, 1000)
        payoff, _ = butterfly_spread(S_range, 90, 100, 110, 12, 6, 2)
        idx_mid = np.argmin(np.abs(S_range - 100))
        assert payoff[idx_mid] > 0

    def test_strategy_metrics_breakevens(self):
        S_range = np.linspace(50, 150, 1000)
        payoff, _ = straddle(S_range, 100, 5, 5, "long")
        metrics = strategy_metrics(S_range, payoff)
        assert len(metrics["breakevens"]) == 2  # straddle 有两个盈亏平衡点