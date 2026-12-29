from pathlib import Path

from dotenv import load_dotenv

_ROOT = Path(__file__).resolve().parent.parent
if (_ROOT / "pyproject.toml").is_file():
    load_dotenv(_ROOT / ".env", override=True)

from .reasoning import (
    build_chain,
    discover_regimes,
    get_cause_effect,
    get_event,
    get_market,
    get_market_outcomes,
)
from .utils import build_chains, detect_mode

__all__ = [
    "build_chain",
    "build_chains",
    "detect_mode",
    "discover_regimes",
    "get_cause_effect",
    "get_event",
    "get_market",
    "get_market_outcomes",
]
