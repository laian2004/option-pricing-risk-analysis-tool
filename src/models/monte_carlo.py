"""蒙特卡洛模拟期权定价"""

import numpy as np


def simulate_gbm_paths(
    S: float, r: float, sigma: float, T: float,
    n_steps: int = 252, n_paths: int = 10000, seed: int = 42,
) -> np.ndarray:
    """几何布朗运动路径模拟

    Returns:
        paths: (n_paths, n_steps + 1) 数组，包含初始价格
    """
    rng = np.random.RandomState(seed)
    dt = T / n_steps
    paths = np.zeros((n_paths, n_steps + 1))
    paths[:, 0] = S

    z = rng.standard_normal((n_paths, n_steps))
    for t in range(1, n_steps + 1):
        paths[:, t] = paths[:, t - 1] * np.exp(
            (r - 0.5 * sigma ** 2) * dt + sigma * np.sqrt(dt) * z[:, t - 1]
        )
    return paths


def mc_european_option(
    S: float, K: float, r: float, sigma: float, T: float,
    option_type: str = "call", n_paths: int = 100000, seed: int = 42,
) -> dict:
    """蒙特卡洛欧式期权定价"""
    rng = np.random.RandomState(seed)
    z = rng.standard_normal(n_paths)
    ST = S * np.exp((r - 0.5 * sigma ** 2) * T + sigma * np.sqrt(T) * z)

    if option_type.lower() == "call":
        payoffs = np.maximum(ST - K, 0)
    else:
        payoffs = np.maximum(K - ST, 0)

    discount = np.exp(-r * T)
    price = discount * payoffs.mean()
    std_err = discount * payoffs.std() / np.sqrt(n_paths)

    return {
        "price": round(float(price), 4),
        "std_error": round(float(std_err), 6),
        "ci_95_lower": round(float(price - 1.96 * std_err), 4),
        "ci_95_upper": round(float(price + 1.96 * std_err), 4),
        "n_paths": n_paths,
    }


def mc_asian_option(
    S: float, K: float, r: float, sigma: float, T: float,
    option_type: str = "call", n_paths: int = 50000, n_steps: int = 252, seed: int = 42,
) -> dict:
    """蒙特卡洛亚式期权定价（算术平均）"""
    paths = simulate_gbm_paths(S, r, sigma, T, n_steps, n_paths, seed)
    avg_prices = paths[:, 1:].mean(axis=1)

    if option_type.lower() == "call":
        payoffs = np.maximum(avg_prices - K, 0)
    else:
        payoffs = np.maximum(K - avg_prices, 0)

    discount = np.exp(-r * T)
    price = discount * payoffs.mean()
    std_err = discount * payoffs.std() / np.sqrt(n_paths)

    return {
        "price": round(float(price), 4),
        "std_error": round(float(std_err), 6),
        "ci_95_lower": round(float(price - 1.96 * std_err), 4),
        "ci_95_upper": round(float(price + 1.96 * std_err), 4),
    }


def mc_barrier_option(
    S: float, K: float, r: float, sigma: float, T: float,
    barrier: float, barrier_type: str = "down-and-out",
    option_type: str = "call", n_paths: int = 50000, n_steps: int = 252, seed: int = 42,
) -> dict:
    """蒙特卡洛障碍期权定价"""
    paths = simulate_gbm_paths(S, r, sigma, T, n_steps, n_paths, seed)
    ST = paths[:, -1]

    if barrier_type == "down-and-out":
        alive = paths.min(axis=1) > barrier
    elif barrier_type == "up-and-out":
        alive = paths.max(axis=1) < barrier
    elif barrier_type == "down-and-in":
        alive = paths.min(axis=1) <= barrier
    elif barrier_type == "up-and-in":
        alive = paths.max(axis=1) >= barrier
    else:
        raise ValueError(f"未知障碍类型: {barrier_type}")

    if option_type.lower() == "call":
        payoffs = np.maximum(ST - K, 0) * alive
    else:
        payoffs = np.maximum(K - ST, 0) * alive

    discount = np.exp(-r * T)
    price = discount * payoffs.mean()
    std_err = discount * payoffs.std() / np.sqrt(n_paths)

    return {
        "price": round(float(price), 4),
        "std_error": round(float(std_err), 6),
        "ci_95_lower": round(float(price - 1.96 * std_err), 4),
        "ci_95_upper": round(float(price + 1.96 * std_err), 4),
    }
