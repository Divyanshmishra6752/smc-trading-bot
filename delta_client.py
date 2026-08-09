"""
REST client for official Delta Exchange API v2 with HMAC SHA256 authentication.
Configured for Delta Exchange India (api.india.delta.exchange).
"""

import hmac
import hashlib
import time
import json
import logging
import requests
import pandas as pd
from typing import Dict, Any, Optional, List

logger = logging.getLogger("DeltaClient")


class DeltaClient:
    """REST Client for official Delta Exchange API endpoints."""

    # Set to 'https://api.india.delta.exchange' for Delta India accounts
    # Set to 'https://api.delta.exchange' for Global Delta accounts
    BASE_URL: str = "https://api.india.delta.exchange"

    def __init__(self, api_key: str, api_secret: str) -> None:
        """
        Initialize the Delta Client with API authentication keys.

        :param api_key: Delta Exchange API Key.
        :param api_secret: Delta Exchange API Secret.
        """
        self.api_key = api_key
        self.api_secret = api_secret

    def _generate_signature(
        self,
        method: str,
        timestamp: str,
        path: str,
        query_string: str = "",
        payload: str = ""
    ) -> str:
        """
        Generates HMAC SHA256 signature required by Delta Exchange API.
        Signature string formula: METHOD + TIMESTAMP + PATH + QUERY_STRING + PAYLOAD
        """
        signature_data = method.upper() + timestamp + path + query_string + payload
        return hmac.new(
            self.api_secret.encode("utf-8"),
            signature_data.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None,
        max_retries: int = 3
    ) -> Dict[str, Any]:
        """
        Executes an authenticated HTTP request with retry handling and error safety.

        :param method: HTTP method ('GET', 'POST', 'DELETE').
        :param path: Relative endpoint path.
        :param params: URL query parameters dictionary.
        :param data: JSON payload dictionary.
        :param max_retries: Retry count for network errors or rate limits.
        :return: JSON response dictionary.
        """
        url = f"{self.BASE_URL}{path}"
        timestamp = str(int(time.time()))
        query_string = ""
        payload = ""

        if params:
            query_string = "?" + "&".join([f"{k}={v}" for k, v in sorted(params.items())])
            url += query_string

        if data:
            payload = json.dumps(data)

        signature = self._generate_signature(
            method=method,
            timestamp=timestamp,
            path=path,
            query_string=query_string,
            payload=payload
        )

        headers = {
            "api-key": self.api_key,
            "signature": signature,
            "timestamp": timestamp,
            "Content-Type": "application/json",
            "User-Agent": "Python-SMC-Bot/1.0"
        }

        for attempt in range(1, max_retries + 1):
            try:
                response = requests.request(
                    method=method.upper(),
                    url=url,
                    headers=headers,
                    data=payload if data else None,
                    timeout=10
                )

                if response.status_code == 401:
                    logger.error("401 Unauthorized: Invalid API Key, Secret, or BASE_URL endpoint in config.py.")
                    return {}

                if response.status_code == 429:
                    wait_time = attempt * 2
                    logger.warning(f"Rate limited (429). Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                    continue

                response.raise_for_status()
                return response.json()

            except requests.RequestException as error:
                logger.warning(f"Attempt {attempt}/{max_retries} failed for {method.upper()} {path}: {error}")
                if attempt == max_retries:
                    logger.error(f"Permanent API failure on endpoint: {path}")
                    return {}
                time.sleep(attempt * 1.5)

        return {}

    def _resolution_to_seconds(self, resolution: str) -> int:
        """
        Converts timeframe resolution strings (e.g. '15m', '1h') to total seconds.

        :param resolution: Resolution string.
        :return: Integer equivalent in seconds.
        """
        unit = resolution[-1].lower()
        value = int(resolution[:-1])
        if unit == "m":
            return value * 60
        elif unit == "h":
            return value * 3600
        elif unit == "d":
            return value * 86400
        return 60

    def get_wallet_balance(self) -> float:
        """
        Fetch available wallet balance in USDT, USD, or INR.

        :return: Available wallet balance float amount.
        """
        res = self._request("GET", "/v2/wallet/balances")
        balances = res.get("result", [])
        for item in balances:
            if item.get("asset_symbol") in ("USDT", "USD", "INR"):
                return float(item.get("available_balance", 0.0))
        return 0.0

    def get_ticker(self, symbol: str) -> Dict[str, Any]:
        """
        Fetch market price ticker for specified symbol.

        :param symbol: Instrument symbol string.
        :return: Ticker details dictionary.
        """
        res = self._request("GET", f"/v2/tickers/{symbol}")
        return res.get("result", {})

    def get_candles(self, symbol: str, resolution: str, limit: int = 500) -> pd.DataFrame:
        """
        Fetch OHLCV historical candle data using explicitly calculated start and end unix timestamps.

        :param symbol: Instrument contract symbol (e.g., 'XAUTUSD').
        :param resolution: Candle timeframe ('15m', '1h').
        :param limit: Number of historical candles to request.
        :return: Processed pandas DataFrame containing OHLCV columns.
        """
        end_time = int(time.time())
        step_seconds = self._resolution_to_seconds(resolution)
        start_time = end_time - (step_seconds * limit)

        params = {
            "symbol": symbol,
            "resolution": resolution,
            "start": str(start_time),
            "end": str(end_time)
        }

        res = self._request("GET", "/v2/history/candles", params=params)
        raw_candles = res.get("result", [])

        if not raw_candles:
            return pd.DataFrame()

        df = pd.DataFrame(raw_candles)
        df = df.rename(columns={
            "time": "timestamp",
            "open": "open",
            "high": "high",
            "low": "low",
            "close": "close",
            "volume": "volume"
        })

        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="s", utc=True)
        for col in ["open", "high", "low", "close", "volume"]:
            df[col] = df[col].astype(float)

        return df.sort_values("timestamp").reset_index(drop=True)

    def place_order(
        self,
        symbol: str,
        size: int,
        side: str,
        order_type: str = "market_order",
        limit_price: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Place market or limit order.

        :param symbol: Contract symbol string.
        :param size: Number of contracts integer.
        :param side: 'buy' or 'sell'.
        :param order_type: 'market_order' or 'limit_order'.
        :param limit_price: Limit price level if applicable.
        :return: Response dictionary.
        """
        payload: Dict[str, Any] = {
            "product_symbol": symbol,
            "size": int(size),
            "side": side.lower(),
            "order_type": order_type
        }
        if limit_price is not None:
            payload["limit_price"] = str(limit_price)

        logger.info(f"Placing Order | Symbol: {symbol} | Side: {side} | Size: {size}")
        return self._request("POST", "/v2/orders", data=payload)

    def place_stop_loss_order(self, symbol: str, size: int, side: str, stop_price: float) -> Dict[str, Any]:
        """
        Place stop-loss trigger order.

        :param symbol: Contract symbol string.
        :param size: Quantity of contracts.
        :param side: Trigger side.
        :param stop_price: Trigger price level.
        :return: Response dictionary.
        """
        payload = {
            "product_symbol": symbol,
            "size": int(size),
            "side": side.lower(),
            "order_type": "stop_market_order",
            "stop_price": str(stop_price)
        }
        logger.info(f"Placing Stop Loss | Symbol: {symbol} | Trigger: {stop_price}")
        return self._request("POST", "/v2/orders", data=payload)

    def place_take_profit_order(self, symbol: str, size: int, side: str, stop_price: float) -> Dict[str, Any]:
        """
        Place take-profit trigger order.

        :param symbol: Contract symbol string.
        :param size: Quantity of contracts.
        :param side: Trigger side.
        :param stop_price: Trigger price level.
        :return: Response dictionary.
        """
        payload = {
            "product_symbol": symbol,
            "size": int(size),
            "side": side.lower(),
            "order_type": "take_profit_market_order",
            "stop_price": str(stop_price)
        }
        logger.info(f"Placing Take Profit | Symbol: {symbol} | Trigger: {stop_price}")
        return self._request("POST", "/v2/orders", data=payload)

    def get_open_positions(self, symbol: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Fetch active open margined positions.

        :param symbol: Optional product symbol filter.
        :return: List of open position dictionaries.
        """
        res = self._request("GET", "/v2/positions/margined")
        positions = res.get("result", [])

        active = []
        for pos in positions:
            if float(pos.get("size", 0)) != 0:
                if symbol is None or pos.get("product_symbol") == symbol:
                    active.append(pos)
        return active

    def cancel_open_orders(self, symbol: str) -> Dict[str, Any]:
        """
        Cancel all pending open orders for specified product symbol.

        :param symbol: Contract symbol string.
        :return: Cancellation result dictionary.
        """
        payload = {"product_symbol": symbol}
        logger.info(f"Cancelling pending orders for symbol: {symbol}")
        return self._request("DELETE", "/v2/orders/all", data=payload)