"""
Configuration module containing trading parameters, risk settings, and API credentials.
"""

# Delta Exchange API Credentials
DELTA_API_KEY = "YOUR_DELTA_API_KEY"
DELTA_API_SECRET = "YOUR_DELTA_API_SECRET"

# Telegram Bot Credentials
TELEGRAM_BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
TELEGRAM_CHAT_ID = "YOUR_TELEGRAM_CHAT_ID"

# Symbol & Timeframes (Execution shifted to 1H)
SYMBOL = "XAUTUSD"
HTF_TIMEFRAME = "4h"    # Higher Timeframe for Macro Context
LTF_TIMEFRAME = "1h"    # Primary Entry / Execution Timeframe
CANDLE_FETCH_LIMIT = 500

# Risk Management
RISK_PER_TRADE_PCT = 1.0     # Risk 1% of account balance per trade
RISK_REWARD_RATIO = 7.0      # Mandatory 1:7 Risk-to-Reward ratio
MAX_TRADES_PER_DAY = 2       # Maximum 2 executed trades per day

# Volatility & Strategy Settings
ATR_PERIOD = 14
ATR_MIN_THRESHOLD = 1.5      # Minimum 1h ATR volatility threshold
SWING_LOOKBACK = 3           # Left and right bar lookback for swing pivot detection

# Trading Session Hours (UTC)
LONDON_SESSION_START = 7     # 07:00 UTC
LONDON_SESSION_END = 16      # 16:00 UTC
NY_SESSION_START = 13        # 13:00 UTC
NY_SESSION_END = 22          # 22:00 UTC