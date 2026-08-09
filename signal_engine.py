"""
SMC Signal Engine: Modified to ONLY target the LAST Order Block before the CHoCH break,
matching the Pine Script backtester behavior exactly with 1:7 Risk-to-Reward ratio.
"""

from typing import Optional, Dict, Any
import pandas as pd
from ta.volatility import AverageTrueRange

import config
from market_structure import detect_choch
from liquidity import detect_liquidity_sweeps
from order_blocks import identify_bullish_obs, identify_bearish_obs, get_last_ob
from sessions import is_valid_session


def generate_signal(df_15m: pd.DataFrame, df_1h: pd.DataFrame) -> Optional[Dict[str, Any]]:
    """Generates SMC trade setups strictly using the Last Order Block."""
    if df_15m is None or df_15m.empty or len(df_15m) < 50:
        return None

    last_dt = df_15m["timestamp"].iloc[-1]
    if not is_valid_session(last_dt):
        return None

    # Volatility Filter (ATR)
    atr = AverageTrueRange(
        high=df_15m["high"],
        low=df_15m["low"],
        close=df_15m["close"],
        window=config.ATR_PERIOD
    ).average_true_range()

    if atr.iloc[-1] < config.ATR_MIN_THRESHOLD:
        return None

    df_proc = detect_liquidity_sweeps(df_15m)
    df_proc = detect_choch(df_proc)

    curr_idx = len(df_proc) - 1
    current_candle = df_proc.iloc[curr_idx]
    lookback = max(0, curr_idx - 30)
    recent_df = df_proc.iloc[lookback:curr_idx]

    # --- LONG SETUP (LAST OB ONLY) ---
    sweeps_low = recent_df[recent_df["sweep_low"]]
    if not sweeps_low.empty:
        sweep_idx = sweeps_low.index[-1]
        
        window_df = df_proc.iloc[sweep_idx:curr_idx]
        choch_events = window_df[window_df["choch_bullish"]]

        if not choch_events.empty:
            choch_idx = choch_events.index[0]
            obs = identify_bullish_obs(df_proc, choch_idx)
            
            # Select ONLY the Last Order Block formed right before CHoCH
            last_ob = get_last_ob(obs)

            if last_ob:
                in_ob_zone = (current_candle["low"] <= last_ob["high"]) and (current_candle["high"] >= last_ob["low"])
                is_bullish_close = current_candle["close"] > current_candle["open"]

                if in_ob_zone and is_bullish_close:
                    entry = float(current_candle["close"])
                    sl = float(last_ob["low"]) - 0.20
                    risk = entry - sl
                    if risk > 0:
                        # MANDATORY 1:7 RISK TO REWARD
                        tp = entry + (config.RISK_REWARD_RATIO * risk)

                        return {
                            "side": "LONG",
                            "entry": round(entry, 2),
                            "sl": round(sl, 2),
                            "tp": round(tp, 2),
                            "rr": config.RISK_REWARD_RATIO,
                            "timestamp": current_candle["timestamp"].strftime("%Y-%m-%d %H:%M UTC")
                        }

    # --- SHORT SETUP (LAST OB ONLY) ---
    sweeps_high = recent_df[recent_df["sweep_high"]]
    if not sweeps_high.empty:
        sweep_idx = sweeps_high.index[-1]

        window_df = df_proc.iloc[sweep_idx:curr_idx]
        choch_events = window_df[window_df["choch_bearish"]]

        if not choch_events.empty:
            choch_idx = choch_events.index[0]
            obs = identify_bearish_obs(df_proc, choch_idx)
            
            # Select ONLY the Last Order Block formed right before CHoCH
            last_ob = get_last_ob(obs)

            if last_ob:
                in_ob_zone = (current_candle["high"] >= last_ob["low"]) and (current_candle["low"] <= last_ob["high"])
                is_bearish_close = current_candle["close"] < current_candle["open"]

                if in_ob_zone and is_bearish_close:
                    entry = float(current_candle["close"])
                    sl = float(last_ob["high"]) + 0.20
                    risk = sl - entry
                    if risk > 0:
                        # MANDATORY 1:7 RISK TO REWARD
                        tp = entry - (config.RISK_REWARD_RATIO * risk)

                        return {
                            "side": "SHORT",
                            "entry": round(entry, 2),
                            "sl": round(sl, 2),
                            "tp": round(tp, 2),
                            "rr": config.RISK_REWARD_RATIO,
                            "timestamp": current_candle["timestamp"].strftime("%Y-%m-%d %H:%M UTC")
                        }

    return None