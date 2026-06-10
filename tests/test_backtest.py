from __future__ import annotations

import pandas as pd

from qtf import BacktestEngine, BuyAndHoldStrategy, MovingAverageCrossStrategy


def test_buy_and_hold_uses_previous_signal_to_avoid_lookahead() -> None:
    prices = pd.DataFrame(
        {"close": [100.0, 110.0, 121.0]},
        index=pd.bdate_range("2024-01-01", periods=3),
    )
    engine = BacktestEngine(initial_capital=100.0, commission_bps=0.0, slippage_bps=0.0)

    result = engine.run(prices, BuyAndHoldStrategy())

    assert result.held_weights.tolist() == [0.0, 1.0, 1.0]
    assert result.returns.round(4).tolist() == [0.0, 0.1, 0.1]
    assert round(result.equity.iloc[-1], 2) == 121.0


def test_moving_average_strategy_stays_flat_until_slow_window_exists() -> None:
    prices = pd.DataFrame(
        {"close": [10.0, 11.0, 12.0, 13.0, 14.0]},
        index=pd.bdate_range("2024-01-01", periods=5),
    )
    strategy = MovingAverageCrossStrategy(fast_window=2, slow_window=4)

    signals = strategy.generate_signals(prices)

    assert signals.iloc[:3].tolist() == [0.0, 0.0, 0.0]
    assert signals.iloc[3] == 1.0


def test_transaction_cost_reduces_equity() -> None:
    prices = pd.DataFrame(
        {"close": [100.0, 100.0, 100.0]},
        index=pd.bdate_range("2024-01-01", periods=3),
    )
    engine = BacktestEngine(initial_capital=100.0, commission_bps=10.0, slippage_bps=0.0)

    result = engine.run(prices, BuyAndHoldStrategy())

    assert result.equity.iloc[-1] < 100.0
    assert result.trades["cost"].sum() > 0.0

