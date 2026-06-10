from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

import pandas as pd


class Strategy(ABC):
    """A strategy maps historical prices to target portfolio weights."""

    @abstractmethod
    def generate_signals(self, prices: pd.DataFrame) -> pd.Series:
        """Return target weights indexed like prices, usually between -1 and 1."""


class BuyAndHoldStrategy(Strategy):
    def generate_signals(self, prices: pd.DataFrame) -> pd.Series:
        return pd.Series(1.0, index=prices.index, name="target_weight")


@dataclass(frozen=True)
class MovingAverageCrossStrategy(Strategy):
    fast_window: int = 20
    slow_window: int = 60
    long_only: bool = True

    def __post_init__(self) -> None:
        if self.fast_window <= 0 or self.slow_window <= 0:
            raise ValueError("Moving average windows must be positive.")
        if self.fast_window >= self.slow_window:
            raise ValueError("fast_window should be smaller than slow_window.")

    def generate_signals(self, prices: pd.DataFrame) -> pd.Series:
        close = prices["close"]
        fast = close.rolling(self.fast_window).mean()
        slow = close.rolling(self.slow_window).mean()

        if self.long_only:
            signal = (fast > slow).astype(float)
        else:
            signal = pd.Series(-1.0, index=prices.index)
            signal[fast > slow] = 1.0

        signal[slow.isna()] = 0.0
        return signal.rename("target_weight")

