from __future__ import annotations

from pathlib import Path

import pandas as pd


def load_price_csv(path: str | Path, date_col: str = "date") -> pd.DataFrame:
    """Load OHLCV-style price data and set a sorted DatetimeIndex."""
    data = pd.read_csv(path)
    if date_col not in data.columns:
        raise ValueError(f"CSV must contain a '{date_col}' column.")

    data[date_col] = pd.to_datetime(data[date_col])
    data = data.set_index(date_col).sort_index()
    return normalize_price_frame(data)


def normalize_price_frame(prices: pd.Series | pd.DataFrame) -> pd.DataFrame:
    """Return a DataFrame with at least one numeric 'close' column."""
    if isinstance(prices, pd.Series):
        frame = prices.to_frame(name="close")
    else:
        frame = prices.copy()

    if "close" not in frame.columns:
        raise ValueError("Price data must be a Series or a DataFrame with a 'close' column.")

    frame = frame.sort_index()
    frame["close"] = pd.to_numeric(frame["close"], errors="coerce")
    frame = frame.dropna(subset=["close"])

    if frame.empty:
        raise ValueError("Price data is empty after cleaning.")

    return frame

