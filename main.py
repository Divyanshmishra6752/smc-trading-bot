# ==========================================
# FILE 10: main.py
# ==========================================
"""
Main execution script for SMC Delta Exchange Bot (XAUTUSD.P).
Handles system path resolution automatically to support single-folder setups without import errors.
"""

import os
import sys

# AUTOMATIC MODULE RESOLUTION: Ensures Python finds all files in the directory
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import time
import logging
from datetime import datetime, timezone

import config
from delta_client import DeltaClient
from signal_engine import generate_signal
from position_sizing import calculate_position_size
from telegram_alerts import send_telegram_message

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s"
)
logger = logging.getLogger("MainBot")


class SMCExecutionEngine:
    """Core Trading Execution Engine."""

    def __init__(self) -> None:
        self.client = DeltaClient(
            api_key=config.DELTA_API_KEY,
            api_secret=config.DELTA_API_SECRET
        )
        self.daily_trade_count = 0
        self.last_trade_day = datetime.now(timezone.utc).date()
        self.last_signal_time = None

    def _reset_daily_counter_if_needed(self) -> None:
        """Resets trade counter every UTC midnight."""
        today = datetime.now(timezone.utc).date()
        if today != self.last_trade_day:
            self.daily_trade_count = 0
            self.last_trade_day = today
            logger.info("New UTC day detected. Resetting daily trade counter.")

    def run_iteration(self) -> None:
        """Runs single scan cycle."""
        self._reset_daily_counter_if_needed()

        if self.daily_trade_count >= config.MAX_TRADES_PER_DAY:
            logger.info(f"Daily limit reached ({config.MAX_TRADES_PER_DAY} trades). Waiting for next day...")
            return

        # Check existing open position
        open_positions = self.client.get_open_positions(config.SYMBOL)
        if len(open_positions) > 0:
            logger.info(f"Active position exists for {config.SYMBOL}. Skipping scan...")
            return

        # Fetch market candles
        df_15m = self.client.get_candles(config.SYMBOL, config.LTF_TIMEFRAME, limit=config.CANDLE_FETCH_LIMIT)
        df_1h = self.client.get_candles(config.SYMBOL, config.HTF_TIMEFRAME, limit=config.CANDLE_FETCH_LIMIT)

        if df_15m.empty or df_1h.empty:
            logger.warning("Failed to fetch candle data. Retrying next cycle...")
            return

        # Generate SMC Signal
        signal = generate_signal(df_15m, df_1h)
        if not signal:
            logger.info("Scanning market... No active SMC setup found.")
            return

        if self.last_signal_time == signal["timestamp"]:
            return
        self.last_signal_time = signal["timestamp"]

        # Calculate lot size
        balance = self.client.get_wallet_balance()
        qty = calculate_position_size(
            account_balance=balance,
            risk_pct=config.RISK_PER_TRADE_PCT,
            entry_price=signal["entry"],
            sl_price=signal["sl"]
        )

        if qty <= 0:
            logger.error("Calculated order quantity is 0. Skipping trade.")
            return

        logger.info(f"Signal Detected! Executing {signal['side']} | Entry: {signal['entry']} | SL: {signal['sl']} | TP: {signal['tp']}")

        # Place market order
        side = "buy" if signal["side"] == "LONG" else "sell"
        order_res = self.client.place_order(config.SYMBOL, qty, side, order_type="market_order")

        if "result" not in order_res:
            logger.error(f"Order placement failed: {order_res}")
            send_telegram_message(f"⚠️ *Order Placement Failed*: `{order_res}`")
            return

        # Place SL and TP
        sl_tp_side = "sell" if signal["side"] == "LONG" else "buy"
        self.client.place_stop_loss_order(config.SYMBOL, qty, sl_tp_side, signal["sl"])
        self.client.place_take_profit_order(config.SYMBOL, qty, sl_tp_side, signal["tp"])

        self.daily_trade_count += 1

        # Telegram Alert
        alert_msg = (
            f"📢 *{config.SYMBOL} {signal['side']}*\n"
            f"Entry: {signal['entry']:.2f}\n"
            f"SL: {signal['sl']:.2f}\n"
            f"TP: {signal['tp']:.2f}\n"
            f"RR: 1:{int(signal['rr'])}\n"
            f"Time: {signal['timestamp']}"
        )
        send_telegram_message(alert_msg)

    def start(self) -> None:
        """Starts loop running every 60 seconds."""
        logger.info(f"Initializing SMC Trading Bot for {config.SYMBOL}...")
        send_telegram_message(f"🚀 *SMC Trading Bot Initialized for {config.SYMBOL}*")

        while True:
            try:
                self.run_iteration()
            except KeyboardInterrupt:
                logger.info("Manual shutdown triggered. Terminating gracefully...")
                send_telegram_message("🛑 *SMC Bot Shutdown Gracefully*")
                sys.exit(0)
            except Exception as err:
                logger.error(f"Error in execution cycle: {err}", exc_info=True)
                send_telegram_message(f"⚠️ *Execution Error*: `{err}`")

            time.sleep(60)


if __name__ == "__main__":
    bot = SMCExecutionEngine()
    bot.start()