"""
Binance Futures Testnet client wrapper.
"""

import logging
import os
from typing import Any, Dict, Optional

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from dotenv import load_dotenv

from .validators import OrderType, Side

logger = logging.getLogger(__name__)


class BinanceClientInitializationError(RuntimeError):
    """Raised when the Binance client cannot be initialized due to configuration issues."""


class BinanceFuturesClient:
    """
    Wrapper around the python-binance Client configured for Binance USDT-M Futures Testnet.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        testnet: bool = True,
        futures_url: str = "https://testnet.binancefuture.com/fapi",
    ) -> None:
        """
        Initialize the Binance Futures client.

        Args:
            api_key: Binance API key. Loaded from environment if not provided.
            api_secret: Binance API secret. Loaded from environment if not provided.
            testnet: Whether to use testnet mode. Defaults to True.
            futures_url: Futures base URL for the client. Defaults to Binance Futures Testnet.

        Raises:
            BinanceClientInitializationError: If API credentials are missing.
        """
        load_dotenv()

        api_key = api_key or os.getenv("BINANCE_API_KEY")
        api_secret = api_secret or os.getenv("BINANCE_API_SECRET")

        if not api_key or not api_secret:
            raise BinanceClientInitializationError(
                "Missing API credentials. Ensure BINANCE_API_KEY and BINANCE_API_SECRET are set."
            )

        self._client = Client(api_key=api_key, api_secret=api_secret, testnet=testnet)

        # Configure Futures Testnet URL explicitly.
        # python-binance exposes FUTURES_URL which we can override.
        self._client.FUTURES_URL = futures_url  # type: ignore[attr-defined]

        logger.info("Initialized Binance Futures Testnet client.")

    def place_order(
        self,
        symbol: str,
        side: Side,
        order_type: OrderType,
        quantity: float,
        price: Optional[float] = None,
        time_in_force: Optional[str] = "GTC",
    ) -> Dict[str, Any]:
        """
        Place a futures order via Binance Futures Testnet.

        Args:
            symbol: Trading symbol, e.g. 'BTCUSDT'.
            side: Order side, 'BUY' or 'SELL'.
            order_type: Order type, 'MARKET' or 'LIMIT'.
            quantity: Order quantity.
            price: Limit price (required for LIMIT, ignored for MARKET).
            time_in_force: Time in force, e.g. 'GTC' for LIMIT orders.

        Returns:
            Raw order response as a dictionary.

        Raises:
            BinanceAPIException: If the Binance API returns an error.
            BinanceRequestException: For network/request errors.
        """
        payload: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            if price is None:
                raise ValueError("Price must be provided for LIMIT orders.")
            payload["price"] = price
            payload["timeInForce"] = time_in_force or "GTC"

        logger.info("Sending futures order request: %s", payload)

        try:
            response = self._client.futures_create_order(**payload)
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error("Error placing futures order: %s", exc)
            raise

        logger.info("Received futures order response: %s", response)
        return response

