"""
Configuration module containing trading parameters, risk settings, and API credentials.
Replace placeholder strings with your actual Delta Exchange and Telegram credentials.
"""

# Delta Exchange API Credentials
DELTA_API_KEY = ""
DELTA_API_SECRET = ""

# Telegram Bot Credentials
TELEGRAM_BOT_TOKEN = "8742540304:AAEA7wfoePJOXp246jHt5-UzwT47ZPx3Zoo"
TELEGRAM_CHAT_ID = "6003067884"

# Symbol & Timeframes (Exact Delta Exchange India Contract Identifier)
SYMBOL = "XAUTUSD"
HTF_TIMEFRAME = "1h"
LTF_TIMEFRAME = "15m"
CANDLE_FETCH_LIMIT = 500

# Risk Management
RISK_PER_TRADE_PCT = 1.0     # Risk 1% of account balance per trade
RISK_REWARD_RATIO = 7.0      # Mandatory 1:7 Risk-to-Reward ratio
MAX_TRADES_PER_DAY = 2       # Maximum 2 executed trades per day

# Volatility & Strategy Settings
ATR_PERIOD = 14
ATR_MIN_THRESHOLD = 1.0      # Minimum ATR threshold to filter low-volatility periods
SWING_LOOKBACK = 3           # Left and right bar lookback for swing pivot detection

# Trading Session Hours (UTC)
LONDON_SESSION_START = 7     # 07:00 UTC
LONDON_SESSION_END = 16      # 16:00 UTC
NY_SESSION_START = 13        # 13:00 UTC
NY_SESSION_END = 22          # 22:00 UTC