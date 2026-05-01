# Binance Futures Testnet Trading Bot

A clean, structured Python CLI bot for placing orders on the **Binance Futures Testnet (USDT-M)**.

Supports **MARKET**, **LIMIT**, and **STOP_LIMIT** orders with full input validation, structured logging, and proper error handling.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance API wrapper (signing, HTTP)
│   ├── orders.py          # Order placement logic
│   ├── validators.py      # Input validation
│   └── logging_config.py  # Logging setup
├── cli.py                 # CLI entry point
├── logs/
│   └── trading_bot.log    # Log output
├── .env.example           # Credential template
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Clone / download the project

```bash
cd trading_bot
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure API credentials

Copy the example env file and fill in your keys:

```bash
cp .env.example .env
```

Edit `.env`:
```
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
```

Get credentials from: [testnet.binancefuture.com](https://testnet.binancefuture.com) → Log in with GitHub → API Key tab → Generate Key.

---

## How to Run

### Market BUY order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Limit SELL order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 98000
```

### Stop-Limit BUY order (bonus)

```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 59000 --stop-price 59500
```

### Get help

```bash
python cli.py --help
```

---

## Example Output

```
==================================================
  ORDER REQUEST SUMMARY
==================================================
  Type     : MARKET
  Symbol   : BTCUSDT
  Side     : BUY
  Quantity : 0.001
==================================================

==================================================
  ORDER RESPONSE
==================================================
  Order ID     : 4256789123
  Symbol       : BTCUSDT
  Status       : FILLED
  Side         : BUY
  Type         : MARKET
  Quantity     : 0.001
  Executed Qty : 0.001
  Avg Price    : 96423.50
==================================================
  ✅ Order placed successfully!
==================================================
```

---

## Logging

All activity is logged to `logs/trading_bot.log`:

- **INFO level**: order placement steps, session start/end, validation results
- **DEBUG level**: full API request params and raw response bodies (signature redacted)
- **ERROR level**: validation errors, API errors, network failures

---

## Validation Rules

| Parameter   | Rules |
|-------------|-------|
| symbol      | Non-empty, alphanumeric (e.g. BTCUSDT) |
| side        | Must be BUY or SELL |
| type        | Must be MARKET, LIMIT, or STOP_LIMIT |
| quantity    | Must be a positive number |
| price       | Required for LIMIT and STOP_LIMIT; must be positive |
| stop-price  | Required for STOP_LIMIT; must be positive |

---

## Assumptions

- All orders are placed on **Binance Futures Testnet** (`testnet.binancefuture.com`), not real Binance.
- LIMIT orders use **GTC** (Good Till Cancel) time-in-force by default.
- API credentials are loaded from a `.env` file in the project root.
- The bot targets **USDT-M perpetual futures** only.
