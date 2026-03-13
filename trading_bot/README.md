## Binance Futures Testnet Trading Bot (Python CLI)

This project is a small, production-style Python CLI application that places **USDT-M Futures** orders on **Binance Futures Testnet**.  
It demonstrates clean architecture, input validation, logging, and robust error handling.

The bot uses the **python-binance** library, targets **Python 3.10+**, and reads API credentials from environment variables.

---

### Project Structure

```text
trading_bot/
  bot/
    __init__.py
    client.py
    orders.py
    validators.py
    logging_config.py
  cli.py
  logs/
    .gitkeep
  README.md
  requirements.txt
```

- **bot/client.py**: Wrapper around the `python-binance` client configured for Binance Futures Testnet.
- **bot/orders.py**: Business logic for placing MARKET and LIMIT orders.
- **bot/validators.py**: All input validation (symbol, side, order type, quantity, price).
- **bot/logging_config.py**: Central logging configuration (file and console).
- **cli.py**: CLI entry point, argument parsing, validation, and orchestration.
- **logs/**: Directory where `trading_bot.log` is written.

---

### Requirements

- **Python**: 3.10 or newer
- **Binance account** with access to **Futures Testnet**
- Network access to `https://testnet.binancefuture.com`

---

### Setup Instructions

#### 1. Clone or copy the project

Place the `trading_bot` folder in your workspace.

#### 2. Create and activate a virtual environment (recommended)

On Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

On macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

#### 3. Install dependencies

From the `trading_bot` directory:

```bash
pip install -r requirements.txt
```

---

### Setting API Keys

The bot reads credentials from environment variables via **python-dotenv**.

1. Create a `.env` file inside the `trading_bot` directory:

```bash
cd trading_bot
```

Create `.env` (Windows PowerShell example):

```powershell
@"
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
"@ > .env
```

Or on macOS/Linux:

```bash
cat > .env << 'EOF'
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
EOF
```

2. Make sure the API key and secret are **Futures Testnet** keys.

---

### Running the CLI

All commands should be executed from inside the `trading_bot` directory:

```bash
cd trading_bot
```

#### MARKET Order Example

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

#### LIMIT Order Example

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
```

---

### Example Console Output

#### MARKET Order Example Output

```text
Order Request:
Symbol: BTCUSDT
Side: BUY
Type: MARKET
Quantity: 0.01
Price: N/A

Order Response:
Order ID: 123456789
Status: FILLED
Executed Quantity: 0.01
Average Price: 60250.00

Result:
SUCCESS
```

#### LIMIT Order Example Output

```text
Order Request:
Symbol: BTCUSDT
Side: SELL
Type: LIMIT
Quantity: 0.01
Price: 60000.0

Order Response:
Order ID: 987654321
Status: NEW
Executed Quantity: 0.00
Average Price: N/A

Result:
SUCCESS
```

---

### Logging

Logging is configured via `bot/logging_config.py`:

- **Log file**: `logs/trading_bot.log`
- **Outputs**: Both to console (stderr) and log file
- **Format**:

```text
YYYY-MM-DD HH:MM:SS | LEVEL | logger.name | message
```

#### Information Logged

- Initialization of the Binance client
- Order requests (symbol, side, type, quantity, price)
- Order responses from Binance
- Validation errors
- Binance API errors
- Network errors
- Unexpected exceptions (with stack traces in the log)

---

### Example Log Output (Extra Requirement)

Below is **example log output** for one MARKET order and one LIMIT order  
(as it might appear in `logs/trading_bot.log`):

```text
2026-03-13 10:00:01 | INFO | bot.client | Initialized Binance Futures Testnet client.
2026-03-13 10:00:02 | INFO | bot.orders | Placing MARKET order - symbol=BTCUSDT side=BUY quantity=0.01
2026-03-13 10:00:02 | INFO | bot.client | Sending futures order request: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': 0.01}
2026-03-13 10:00:02 | INFO | bot.client | Received futures order response: {'symbol': 'BTCUSDT', 'orderId': 123456789, 'status': 'FILLED', 'executedQty': '0.010', 'avgPrice': '60250.00', ...}
2026-03-13 10:00:02 | INFO | trading_bot.cli | Order placed successfully.

2026-03-13 10:05:10 | INFO | bot.orders | Placing LIMIT order - symbol=BTCUSDT side=SELL quantity=0.01 price=60000.0
2026-03-13 10:05:10 | INFO | bot.client | Sending futures order request: {'symbol': 'BTCUSDT', 'side': 'SELL', 'type': 'LIMIT', 'quantity': 0.01, 'price': 60000.0, 'timeInForce': 'GTC'}
2026-03-13 10:05:11 | INFO | bot.client | Received futures order response: {'symbol': 'BTCUSDT', 'orderId': 987654321, 'status': 'NEW', 'executedQty': '0.000', 'avgPrice': '0', ...}
2026-03-13 10:05:11 | INFO | trading_bot.cli | Order placed successfully.
```

(The `...` indicates additional fields returned by Binance that are omitted for brevity.)

---

### Error Handling

The application handles and logs:

- **Invalid CLI input**  
  - Validation errors raised by `bot.validators.ValidationError`
  - Result printed as `FAILURE` with reason on stdout
- **Binance API errors**  
  - Caught as `BinanceAPIException` or `BinanceRequestException`
- **Network failures**  
  - Caught via `requests.exceptions.RequestException` where applicable
- **Missing required parameters**  
  - Caught during validation (e.g., LIMIT order without price)
- **Invalid order type / side**  
  - Caught by validators (`validate_side`, `validate_order_type`)

Errors **do not crash silently**; they are printed clearly and logged.

---

### Notes

- This bot is intended **only for Binance Futures Testnet** and should not be used with real funds without careful review and modification.
- Before extending, review:
  - `bot/orders.py` for business logic
  - `bot/client.py` for client configuration and endpoints
  - `bot/validators.py` for all input rules

