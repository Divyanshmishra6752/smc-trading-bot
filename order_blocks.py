"""
LuxAlgo-style Order Block module identifying Bullish/Bearish Order Blocks and selecting First and Last OBs.
"""

from typing import List, Dict, Any, Optional
import pandas as pd


def identify_bullish_obs(df: pd.DataFrame, choch_idx: int) -> List[Dict[str, Any]]:
    """Identifies bullish order blocks prior to impulsive up-move."""
    obs = []
    search_start = max(0, choch_idx - 20)
    for i in range(choch_idx - 1, search_start, -1):
        if df["close"].iloc[i] < df["open"].iloc[i]:  # Bearish candle before surge
            obs.append({
                "index": i,
                "timestamp": df["timestamp"].iloc[i],
                "high": df["high"].iloc[i],
                "low": df["low"].iloc[i],
                "open": df["open"].iloc[i],
                "close": df["close"].iloc[i],
                "type": "BULLISH"
            })
    return obs


def identify_bearish_obs(df: pd.DataFrame, choch_idx: int) -> List[Dict[str, Any]]:
    """Identifies bearish order blocks prior to impulsive down-move."""
    obs = []
    search_start = max(0, choch_idx - 20)
    for i in range(choch_idx - 1, search_start, -1):
        if df["close"].iloc[i] > df["open"].iloc[i]:  # Bullish candle before breakdown
            obs.append({
                "index": i,
                "timestamp": df["timestamp"].iloc[i],
                "high": df["high"].iloc[i],
                "low": df["low"].iloc[i],
                "open": df["open"].iloc[i],
                "close": df["close"].iloc[i],
                "type": "BEARISH"
            })
    return obs


def get_first_ob(obs: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Returns the FIRST Order Block formed after the sweep (origin level)."""
    if not obs:
        return None
    return min(obs, key=lambda x: x["index"])


def get_last_ob(obs: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Returns the LAST Order Block formed right before the impulsive structure break."""
    if not obs:
        return None
    return max(obs, key=lambda x: x["index"])