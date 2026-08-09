"""
Market Structure module detecting Swing Highs/Lows, BOS, and CHoCH.
"""

import pandas as pd
import numpy as np


def detect_swing_highs(df: pd.DataFrame, left: int = 3, right: int = 3) -> pd.Series:
    """Detects swing high levels using window lookbacks."""
    swing_highs = pd.Series(np.nan, index=df.index)
    for i in range(left, len(df) - right):
        curr = df["high"].iloc[i]
        if all(curr > df["high"].iloc[i - left:i]) and all(curr > df["high"].iloc[i + 1:i + 1 + right]):
            swing_highs.iloc[i] = curr
    return swing_highs


def detect_swing_lows(df: pd.DataFrame, left: int = 3, right: int = 3) -> pd.Series:
    """Detects swing low levels using window lookbacks."""
    swing_lows = pd.Series(np.nan, index=df.index)
    for i in range(left, len(df) - right):
        curr = df["low"].iloc[i]
        if all(curr < df["low"].iloc[i - left:i]) and all(curr < df["low"].iloc[i + 1:i + 1 + right]):
            swing_lows.iloc[i] = curr
    return swing_lows


def detect_bos(df: pd.DataFrame) -> pd.DataFrame:
    """Identifies Break of Structure (BOS)."""
    df = df.copy()
    df["swing_high"] = detect_swing_highs(df)
    df["swing_low"] = detect_swing_lows(df)
    df["bos_bullish"] = False
    df["bos_bearish"] = False

    last_sh = None
    last_sl = None

    for i in range(len(df)):
        if not np.isnan(df["swing_high"].iloc[i]):
            last_sh = df["swing_high"].iloc[i]
        if not np.isnan(df["swing_low"].iloc[i]):
            last_sl = df["swing_low"].iloc[i]

        close_p = df["close"].iloc[i]
        if last_sh and close_p > last_sh:
            df.loc[df.index[i], "bos_bullish"] = True
            last_sh = None
        elif last_sl and close_p < last_sl:
            df.loc[df.index[i], "bos_bearish"] = True
            last_sl = None

    return df


def detect_choch(df: pd.DataFrame) -> pd.DataFrame:
    """Identifies Change of Character (CHoCH)."""
    df = detect_bos(df)
    df["choch_bullish"] = False
    df["choch_bearish"] = False

    trend = 0
    for i in range(1, len(df)):
        if df["bos_bullish"].iloc[i]:
            if trend == -1:
                df.loc[df.index[i], "choch_bullish"] = True
            trend = 1
        elif df["bos_bearish"].iloc[i]:
            if trend == 1:
                df.loc[df.index[i], "choch_bearish"] = True
            trend = -1

    return df