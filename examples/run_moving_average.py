from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from qtf import BacktestEngine, MovingAverageCrossStrategy  # noqa: E402


def make_synthetic_prices(rows: int = 520, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2022-01-03", periods=rows)
    trend = np.linspace(0.0001, 0.0005, rows)
    noise = rng.normal(0, 0.012, rows)
    log_returns = trend + noise
    close = 100 * np.exp(np.cumsum(log_returns))
    return pd.DataFrame({"close": close}, index=dates)


def main() -> None:
    prices = make_synthetic_prices()
    strategy = MovingAverageCrossStrategy(fast_window=20, slow_window=80)
    engine = BacktestEngine(initial_capital=100_000, commission_bps=1, slippage_bps=2)

    result = engine.run(prices, strategy)

    print("Moving average cross strategy")
    print(result.summary().map(lambda value: f"{value:.4f}"))
    print()
    print("Final equity:", f"{result.equity.iloc[-1]:,.2f}")


if __name__ == "__main__":
    main()

