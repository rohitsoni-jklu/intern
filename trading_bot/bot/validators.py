"""
Input validation utilities for the trading bot.
"""

import re
from typing import Literal


Side = Literal["BUY", "SELL"]
OrderType = Literal["MARKET", "LIMIT"]


class ValidationError(ValueError):
    """Raised when input validation fails."""


_SYMBOL_PATTERN = re.compile(r"^[A-Z0-9_]{4,20}$")


def validate_symbol(symbol: str) -> str:
    """
    Validate trading symbol format.

    Args:
        symbol: Trading symbol, e.g. "BTCUSDT".

    Returns:
        The uppercased symbol if valid.

    Raises:
        ValidationError: If the symbol is invalid.
    """
    if not symbol:
        raise ValidationError("Symbol is required.")
    symbol = symbol.upper()
    if not _SYMBOL_PATTERN.match(symbol):
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Expected uppercase alphanumerics like 'BTCUSDT'."
        )
    return symbol


def validate_side(side: str) -> Side:
    """
    Validate order side.

    Args:
        side: Side string, expected 'BUY' or 'SELL'.

    Returns:
        Normalized side.

    Raises:
        ValidationError: If the side is invalid.
    """
    if not side:
        raise ValidationError("Side is required.")
    side_upper = side.upper()
    if side_upper not in ("BUY", "SELL"):
        raise ValidationError("Side must be either 'BUY' or 'SELL'.")
    return side_upper  # type: ignore[return-value]


def validate_order_type(order_type: str) -> OrderType:
    """
    Validate order type.

    Args:
        order_type: Type string, expected 'MARKET' or 'LIMIT'.

    Returns:
        Normalized order type.

    Raises:
        ValidationError: If the order type is invalid.
    """
    if not order_type:
        raise ValidationError("Order type is required.")
    order_type_upper = order_type.upper()
    if order_type_upper not in ("MARKET", "LIMIT"):
        raise ValidationError("Order type must be either 'MARKET' or 'LIMIT'.")
    return order_type_upper  # type: ignore[return-value]


def validate_quantity(quantity: float) -> float:
    """
    Validate order quantity.

    Args:
        quantity: Order quantity as float.

    Returns:
        The quantity if valid.

    Raises:
        ValidationError: If quantity is invalid.
    """
    try:
        q = float(quantity)
    except (TypeError, ValueError) as exc:  # pragma: no cover - safety
        raise ValidationError("Quantity must be a number.") from exc

    if q <= 0:
        raise ValidationError("Quantity must be greater than 0.")
    return q


def validate_price_for_limit(order_type: OrderType, price: float | None) -> float | None:
    """
    Validate price for LIMIT orders.

    Args:
        order_type: The order type, 'MARKET' or 'LIMIT'.
        price: Optional price value.

    Returns:
        The validated price or None for non-LIMIT orders.

    Raises:
        ValidationError: If a LIMIT order has invalid or missing price.
    """
    if order_type == "MARKET":
        # Price is not used for MARKET orders.
        return None

    if price is None:
        raise ValidationError("Price is required for LIMIT orders.")

    try:
        p = float(price)
    except (TypeError, ValueError) as exc:  # pragma: no cover - safety
        raise ValidationError("Price must be a number.") from exc

    if p <= 0:
        raise ValidationError("Price must be greater than 0 for LIMIT orders.")
    return p

