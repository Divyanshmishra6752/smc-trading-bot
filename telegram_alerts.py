"""
Telegram Alert Handler for sending real-time trade notifications.
"""

import logging
import requests

logger = logging.getLogger("TelegramAlerts")


class TelegramAlerts:
    def __init__(self, bot_token: str, chat_id: str) -> None:
        """
        Initialize Telegram Alert Client.

        :param bot_token: Telegram Bot API Token from @BotFather.
        :param chat_id: Telegram Chat ID.
        """
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"

    def send_alert(self, message: str) -> bool:
        """
        Sends a Markdown-formatted alert message to Telegram.

        :param message: Text string to send.
        :return: True if sent successfully, False otherwise.
        """
        if not self.bot_token or not self.chat_id or "YOUR_TELEGRAM" in self.bot_token:
            logger.warning("Telegram credentials placeholder detected. Skipping alert.")
            return False

        payload = {
            "chat_id": self.chat_id,
            "text": message,
            "parse_mode": "Markdown"
        }

        try:
            response = requests.post(self.api_url, json=payload, timeout=5)
            if response.status_code == 200:
                logger.info("Telegram alert sent successfully.")
                return True
            else:
                logger.error(f"Failed to send Telegram alert: {response.text}")
                return False
        except Exception as error:
            logger.error(f"Exception sending Telegram alert: {error}")
            return False