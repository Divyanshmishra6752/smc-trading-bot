"""
Session Filter module validating UTC hours for London and New York sessions.
"""

from datetime import datetime, timezone
import config


def is_valid_session(dt: datetime = None) -> bool:
    """Validates if timestamp falls inside London or New York sessions."""
    if dt is None:
        dt = datetime.now(timezone.utc)
    elif dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)

    hour = dt.hour
    is_london = config.LONDON_SESSION_START <= hour < config.LONDON_SESSION_END
    is_ny = config.NY_SESSION_START <= hour < config.NY_SESSION_END

    return is_london or is_ny