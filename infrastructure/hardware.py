import os
from typing import Optional

ENV_TAG_ID = "MOCK_TAG_ID"
ENV_HW_CONNECTED = "MOCK_HW_CONNECTED"

_TRUE_VALUES = {"1", "true", "yes", "y", "on"}
_FALSE_VALUES = {"0", "false", "no", "n", "off"}


def _parse_bool_env(key: str, default: bool = False) -> bool:
    """Parse a boolean environment variable in a consistent, centralized way."""
    raw = os.getenv(key, "").strip().lower()
    if not raw:
        return default
    if raw in _TRUE_VALUES:
        return True
    if raw in _FALSE_VALUES:
        return False
    # Unknown value -> fall back to default
    return default


def read_hardware_tag() -> Optional[str]:
    tag = os.getenv(ENV_TAG_ID, "").strip()
    return tag if tag else None


def is_hardware_connected(default: bool = False) -> bool:
    return _parse_bool_env(ENV_HW_CONNECTED, default=default)