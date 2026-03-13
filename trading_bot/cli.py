"""
Command-line interface entry point for the Binance Futures Testnet trading bot.
"""

import argparse
import logging
import sys
from typing import Any, Dict, Optional

from binance.exceptions import BinanceAPIException, BinanceRequestException
import requests

from bot import place_limit_order, place_market_order
from bot.logging_config import setup_logging
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price_for_limit,
    validate_quantity,
    validate_side,
    validate_symbol,
)

logger = logging.getLogger(__name__)


def _parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    """
    Parse CLI arguments.

    Args:
        argv: Optional list of arguments (for testing). If None, uses sys.argv.

    Returns:
        Parsed arguments namespace.
    """
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot - CLI",
    )

    parser.add_argument(
        "--symbol",
        required=True,
        help="Trading symbol, e.g. BTCUSDT.",
    )
    parser.add_argument(
        "--side",
        required=True,
        help="Order side: BUY or SELL.",
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        help="Order type: MARKET or LIMIT.",
    )
    parser.add_argument(
        "--quantity",
        required=True,
        type=float,
        help="Order quantity.",
    )
    parser.add_argument(
        "--price",
        required=False,
        type=float,
        help="Price (required for LIMIT orders).",
    )

    return parser.parse_args(argv)


def _print_order_request_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float],
) -> None:
    """
    Print a clean summary of the order request to stdout.
    """
    print("Order Request:")
    print(f"Symbol: {symbol}")
    print(f"Side: {side}")
    print(f"Type: {order_type}")
    print(f"Quantity: {quantity}")
    print(f"Price: {price if price is not None else 'N/A'}")
    print()


def _print_order_response_summary(response: Dict[str, Any]) -> None:
    """
    Print key order response details to stdout.

    The Binance Futures order response typically includes:
    - orderId
    - status
    - executedQty
    - avgPrice (for futures, may be '0' if not yet filled)
    """
    order_id = response.get("orderId", "N/A")
    status = response.get("status", "N/A")
    executed_qty = response.get("executedQty", "N/A")

    avg_price = response.get("avgPrice") or "N/A"
    if isinstance(avg_price, str) and avg_price == "0":
        avg_price = "N/A"

    print("Order Response:")
    print(f"Order ID: {order_id}")
    print(f"Status: {status}")
    print(f"Executed Quantity: {executed_qty}")
    print(f"Average Price: {avg_price}")
    print()


def main(argv: Optional[list[str]] = None) -> int:
    """
    Main entry point for CLI.

    Returns:
        Exit code (0 for success, non-zero for failure).
    """
    setup_logging()
    args = _parse_args(argv)

    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price_for_limit(order_type, args.price)

        _print_order_request_summary(symbol, side, order_type, quantity, price)

        if order_type == "MARKET":
            response = place_market_order(
                symbol=symbol,
                side=side,
                quantity=quantity,
            )
        else:
            assert price is not None
            response = place_limit_order(
                symbol=symbol,
                side=side,
                quantity=quantity,
                price=price,
            )

        _print_order_response_summary(response)
        print("Result:")
        print("SUCCESS")
        logger.info("Order placed successfully.")
        return 0

    except ValidationError as exc:
        logger.error("Validation error: %s", exc)
        print("Result:")
        print("FAILURE")
        print(f"Reason: {exc}")
        return 1

    except (BinanceAPIException, BinanceRequestException) as exc:
        logger.error("Binance API error: %s", exc)
        print("Result:")
        print("FAILURE")
        print(f"Reason: Binance API error - {exc}")
        return 2

    except requests.exceptions.RequestException as exc:
        logger.error("Network error when calling Binance: %s", exc)
        print("Result:")
        print("FAILURE")
        print(f"Reason: Network error - {exc}")
        return 3

    except Exception as exc:  # pragma: no cover - safety net
        logger.exception("Unexpected error during order placement: %s", exc)
        print("Result:")
        print("FAILURE")
        print("Reason: Unexpected error occurred. Check logs for details.")
        return 99


if __name__ == "__main__":
    sys.exit(main())

