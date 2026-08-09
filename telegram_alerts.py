"""
Telegram notification module for dispatching execution alerts.
"""

import logging
import requests
import config

logger = logging.getLogger("TelegramAlerts")


def send_telegram_message(message: str) -> bool:
    """Sends Markdown message via Telegram Bot API."""
    if not config.TELEGRAM_BOT_TOKEN or config.TELEGRAM_BOT_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN":
        logger.warning("Telegram Bot Token is missing in config.py.")
        return False

    if not config.TELEGRAM_CHAT_ID or config.TELEGRAM_CHAT_ID == "YOUR_TELEGRAM_CHAT_ID":
        logger.warning("Telegram Chat ID is missing in config.py.")
        return False

    url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": config.TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown",
        "disable_web_page_preview": True
    }

    try:
        res = requests.post(url, json=payload, timeout=5)
        res.raise_for_status()
        logger.info("Telegram alert sent successfully.")
        return True
    except requests.RequestException as err:
        logger.error(f"Failed to send Telegram message: {err}")
        return False