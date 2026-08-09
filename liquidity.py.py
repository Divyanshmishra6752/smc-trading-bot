"""
Liquidity Sweep module identifying candles that pierce previous swing points but close back inside structure.
"""

import pandas as pd
import numpy as np


def detect_liquidity_sweeps(df: pd.DataFrame) -> pd.DataFrame:
    """Detects liquidity sweeps on swing high and swing low levels."""
    df = df.copy()
    if "swing_high" not in df.columns:
        from .market_structure import detect_swing_highs, detect_swing_lows
        df["swing_high"] = detect_swing_highs(df)
        df["swing_low"] = detect_swing_lows(df)

    df["sweep_low"] = False
    df["sweep_high"] = False

    active_shs = []
    active_sls = []

    for i in range(len(df)):
        curr_high = df["high"].iloc[i]
        curr_low = df["low"].iloc[i]
        curr_close = df["close"].iloc[i]

        if not np.isnan(df["swing_high"].iloc[i]):
            active_shs.append(df["swing_high"].iloc[i])
        if not np.isnan(df["swing_low"].iloc[i]):
            active_sls.append(df["swing_low"].iloc[i])

        # Check for Low Sweep (Bullish)
        for sl in list(active_sls):
            if curr_low < sl and curr_close > sl:
                df.loc[df.index[i], "sweep_low"] = True
                active_sls.remove(sl)
                break

        # Check for High Sweep (Bearish)
        for sh in list(active_shs):
            if curr_high > sh and curr_close < sh:
                df.loc[df.index[i], "sweep_high"] = True
                active_shs.remove(sh)
                break

    return df