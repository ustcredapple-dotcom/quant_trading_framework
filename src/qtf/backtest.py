from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from qtf.data import normalize_price_frame
from qtf.metrics import summarize_performance
from qtf.strategy import Strategy


@dataclass(frozen=True)
class BacktestResult:
    prices: pd.DataFrame
    target_weights: pd.Series
    held_weights: pd.Series
    returns: pd.Series
    equity: pd.Series
    trades: pd.DataFrame
    stats: dict[str, float]

    def summary(self) -> pd.Series:
        return pd.Series(self.stats)


@dataclass(frozen=True)
class BacktestEngine:
    initial_capital: float = 100_000.0
    commission_bps: float = 1.0
    slippage_bps: float = 1.0
    max_leverage: float = 1.0
    periods_per_year: int = 252
    risk_free_rate: float = 0.0

    def run(self, prices: pd.Series | pd.DataFrame, strategy: Strategy) -> BacktestResult:
        frame = normalize_price_frame(prices)
        target = strategy.generate_signals(frame)
        target = target.reindex(frame.index).ffill().fillna(0.0)
        target = target.clip(lower=-self.max_leverage, upper=self.max_leverage)

        # Today's return can only use yesterday's decision.
        held = target.shift(1).fillna(0.0).rename("held_weight")
        market_returns = frame["close"].pct_change().fillna(0.0)
        turnover = held.diff().abs().fillna(held.abs())
        cost_rate = (self.commission_bps + self.slippage_bps) / 10_000.0
        costs = turnover * cost_rate

        strategy_returns = (held * market_returns - costs).rename("strategy_return")
        equity = (1.0 + strategy_returns).cumprod() * self.initial_capital
        equity = equity.rename("equity")

        trades = pd.DataFrame(
            {
                "target_weight": target,
                "held_weight": held,
                "turnover": turnover,
                "cost": costs,
            }
        )
        stats = summarize_performance(
            equity=equity,
            returns=strategy_returns,
            risk_free_rate=self.risk_free_rate,
            periods_per_year=self.periods_per_year,
        )

        return BacktestResult(
            prices=frame,
            target_weights=target,
            held_weights=held,
            returns=strategy_returns,
            equity=equity,
            trades=trades,
            stats=stats,
        )

