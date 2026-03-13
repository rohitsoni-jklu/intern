"""
Business logic for placing Binance Futures orders.
"""

import logging
from typing import Any, Dict, Optional

from .client import BinanceFuturesClient
from .validators import (
    OrderType,
    Side,
    validate_order_type,
    validate_price_for_limit,
    validate_quantity,
    validate_side,
    validate_symbol,
)

logger = logging.getLogger(__name__)


def _normalize_and_validate_common_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> tuple[str, Side, OrderType, float, Optional[float]]:
    """
    Normalize and validate common order inputs.

    Returns:
        Tuple of (symbol, side, order_type, quantity, price).
    """
    normalized_symbol = validate_symbol(symbol)
    normalized_side = validate_side(side)
    normalized_order_type = validate_order_type(order_type)
    validated_quantity = validate_quantity(quantity)
    validated_price = validate_price_for_limit(normalized_order_type, price)

    return (
        normalized_symbol,
        normalized_side,
        normalized_order_type,
        validated_quantity,
        validated_price,
    )


def place_market_order(
    symbol: str,
    side: str,
    quantity: float,
    client: Optional[BinanceFuturesClient] = None,
) -> Dict[str, Any]:
    """
    Place a MARKET order on Binance Futures Testnet.

    Args:
        symbol: Trading symbol, e.g. 'BTCUSDT'.
        side: Side 'BUY' or 'SELL'.
        quantity: Order quantity.
        client: Optional pre-initialized BinanceFuturesClient instance.

    Returns:
        Order response dictionary.

    Raises:
        ValidationError: If inputs are invalid.
        BinanceAPIException/BinanceRequestException: For Binance API errors.
    """
    symbol_val, side_val, order_type_val, qty_val, _ = _normalize_and_validate_common_inputs(
        symbol=symbol,
        side=side,
        order_type="MARKET",
        quantity=quantity,
    )

    logger.info(
        "Placing MARKET order - symbol=%s side=%s quantity=%s",
        symbol_val,
        side_val,
        qty_val,
    )

    client = client or BinanceFuturesClient()
    response = client.place_order(
        symbol=symbol_val,
        side=side_val,
        order_type=order_type_val,
        quantity=qty_val,
        price=None,
        time_in_force=None,
    )
    return response


def place_limit_order(
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    client: Optional[BinanceFuturesClient] = None,
) -> Dict[str, Any]:
    """
    Place a LIMIT order on Binance Futures Testnet.

    Args:
        symbol: Trading symbol, e.g. 'BTCUSDT'.
        side: Side 'BUY' or 'SELL'.
        quantity: Order quantity.
        price: Limit price.
        client: Optional pre-initialized BinanceFuturesClient instance.

    Returns:
        Order response dictionary.

    Raises:
        ValidationError: If inputs are invalid.
        BinanceAPIException/BinanceRequestException: For Binance API errors.
    """
    symbol_val, side_val, order_type_val, qty_val, price_val = (
        _normalize_and_validate_common_inputs(
            symbol=symbol,
            side=side,
            order_type="LIMIT",
            quantity=quantity,
            price=price,
        )
    )

    assert price_val is not None  # For type checkers

    logger.info(
        "Placing LIMIT order - symbol=%s side=%s quantity=%s price=%s",
        symbol_val,
        side_val,
        qty_val,
        price_val,
    )

    client = client or BinanceFuturesClient()
    response = client.place_order(
        symbol=symbol_val,
        side=side_val,
        order_type=order_type_val,
        quantity=qty_val,
        price=price_val,
        time_in_force="GTC",
    )
    return response

