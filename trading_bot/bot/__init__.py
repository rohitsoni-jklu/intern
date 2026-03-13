"""
Trading bot package exposing core components.
"""

from .client import BinanceFuturesClient
from .orders import place_market_order, place_limit_order

__all__ = [
    "BinanceFuturesClient",
    "place_market_order",
    "place_limit_order",
]

