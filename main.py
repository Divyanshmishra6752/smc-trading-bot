"""
Main entry point for SMC Trading Bot on Delta Exchange.
Monitors 1-hour candle setups, calculates risk-based position size,
places Market/Stop-Loss/Take-Profit orders, and sends real-time Telegram alerts.
"""

import time
import logging
from datetime import datetime
from typing import Dict, Any

import config
from delta_client import DeltaClient
from signal_engine import generate_signal
from position_sizing import calculate_position_size
from telegram_alerts import TelegramAlerts

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s"
)
logger = logging.getLogger("MainBot")


class SMCTradingBot:
    def __init__(self) -> None:
        self.client = DeltaClient(config.DELTA_API_KEY, config.DELTA_API_SECRET)
        self.alerts = TelegramAlerts(config.TELEGRAM_BOT_TOKEN, config.TELEGRAM_CHAT_ID)
        self.trades_today = 0
        self.last_trade_day = datetime.utcnow().day

    def _reset_daily_counter_if_needed(self) -> None:
        """Resets daily trade execution limit counter on UTC day rollover."""
        current_day = datetime.utcnow().day
        if current_day != self.last_trade_day:
            logger.info("New trading day detected (UTC). Resetting daily trade counter.")
            self.trades_today = 0
            self.last_trade_day = current_day

    def run_iteration(self) -> None:
        """Executes a single 1-hour market scan iteration."""
        self._reset_daily_counter_if_needed()

        # Check existing open positions
        open_positions = self.client.get_open_positions(config.SYMBOL)
        if open_positions:
            logger.info(f"Active position exists for {config.SYMBOL}. Skipping signal evaluation.")
            return

        # Check daily trade count limit
        if self.trades_today >= config.MAX_TRADES_PER_DAY:
            logger.info(f"Daily max trades limit reached ({self.trades_today}/{config.MAX_TRADES_PER_DAY}). Skipping.")
            return

        # Fetch 1H (Execution) and 4H (Macro Context) Candles
        df_1h = self.client.get_candles(config.SYMBOL, config.LTF_TIMEFRAME, config.CANDLE_FETCH_LIMIT)
        df_4h = self.client.get_candles(config.SYMBOL, config.HTF_TIMEFRAME, config.CANDLE_FETCH_LIMIT)

        if df_1h.empty:
            logger.warning("Failed to fetch 1h candle data. Retrying next cycle...")
            return

        # Evaluate Signal Engine
        signal = generate_signal(df_1h, df_4h)

        if signal:
            logger.info(f"VALID SMC SIGNAL DETECTED: {signal}")

            # Fetch available wallet balance
            balance = self.client.get_wallet_balance()
            if balance <= 0:
                logger.error("Insufficient wallet balance to place trade.")
                return

            side = signal["side"]
            entry_price = signal["entry"]
            sl_price = signal["sl"]
            tp_price = signal["tp"]

            # Calculate Risk-Based Position Size
            size = calculate_position_size(
                account_balance=balance,
                risk_pct=config.RISK_PER_TRADE_PCT,
                entry_price=entry_price,
                sl_price=sl_price
            )

            if size <= 0:
                logger.warning("Calculated position size is 0 or invalid. Trade skipped.")
                return

            # Cancel any existing stale pending orders
            self.client.cancel_open_orders(config.SYMBOL)

            # Determine execution order sides
            order_side = "buy" if side == "LONG" else "sell"
            exit_side = "sell" if side == "LONG" else "buy"

            # 1. Place Market Order
            order_res = self.client.place_order(
                symbol=config.SYMBOL,
                size=size,
                side=order_side,
                order_type="market_order"
            )

            if not order_res:
                logger.error("Failed to place market order.")
                return

            # 2. Place Stop-Loss Trigger Order
            sl_res = self.client.place_stop_loss_order(
                symbol=config.SYMBOL,
                size=size,
                side=exit_side,
                stop_price=sl_price
            )

            # 3. Place Take-Profit Trigger Order
            tp_res = self.client.place_take_profit_order(
                symbol=config.SYMBOL,
                size=size,
                side=exit_side,
                stop_price=tp_price
            )

            # Increment daily trade counter
            self.trades_today += 1

            # Send Telegram Alert
            alert_msg = (
                f"🚨 *SMC TRADE EXECUTED (1H)* 🚨\n"
                f"*Symbol*: `{config.SYMBOL}`\n"
                f"*Side*: `{side}`\n"
                f"*Size*: `{size} Contracts`\n"
                f"*Entry*: `{entry_price}`\n"
                f"*Stop Loss*: `{sl_price}`\n"
                f"*Take Profit*: `{tp_price}`\n"
                f"*Risk-to-Reward*: `1:{config.RISK_REWARD_RATIO}`\n"
                f"*Time*: `{signal['timestamp']}`"
            )
            self.alerts.send_alert(alert_msg)

        else:
            logger.info("Scanning market... No active SMC setup found.")

    def start(self, poll_interval_seconds: int = 60) -> None:
        """Starts continuous bot monitoring loop."""
        logger.info(f"Initializing SMC Trading Bot for {config.SYMBOL} on 1H timeframe...")
        self.alerts.send_alert(f"🤖 *SMC Trading Bot Started* for `{config.SYMBOL}` (1H Execution)")

        while True:
            try:
                self.run_iteration()
            except Exception as error:
                logger.error(f"Unexpected error in bot execution loop: {error}", exc_info=True)

            time.sleep(poll_interval_seconds)


if __name__ == "__main__":
    bot = SMCTradingBot()
    bot.start(poll_interval_seconds=60)