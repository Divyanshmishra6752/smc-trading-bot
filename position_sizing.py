"""
Position sizing calculator maintaining exact account percentage risk.
"""

import logging

logger = logging.getLogger("PositionSizing")


def calculate_position_size(
    account_balance: float,
    risk_pct: float,
    entry_price: float,
    sl_price: float
) -> int:
    """Calculates order lot size based on account balance and stop loss distance."""
    if account_balance <= 0:
        logger.error("Account balance must be greater than zero.")
        return 0

    risk_amount = account_balance * (risk_pct / 100.0)
    stop_distance = abs(entry_price - sl_price)

    if stop_distance == 0:
        logger.error("Stop loss distance cannot be zero.")
        return 0

    qty = int(risk_amount / stop_distance)
    return max(1, qty)