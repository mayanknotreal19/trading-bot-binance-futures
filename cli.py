"""
CLI entry point for the Binance Futures Testnet Trading Bot.

Usage:
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 60000
  python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 59000 --stop-price 59500
"""

import argparse
import os
import sys

from dotenv import load_dotenv

from bot.client import BinanceClient, BinanceClientError
from bot.logging_config import setup_logger
from bot.orders import (
    place_limit_order,
    place_market_order,
    place_stop_limit_order,
    print_order_response,
    print_order_summary,
)
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

load_dotenv()
logger = setup_logger()


def parse_args():
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Market BUY:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  Limit SELL:
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 60000

  Stop-Limit BUY:
    python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 59000 --stop-price 59500
        """
    )
    parser.add_argument("--symbol",     required=True,  help="Trading pair symbol (e.g. BTCUSDT)")
    parser.add_argument("--side",       required=True,  help="Order side: BUY or SELL")
    parser.add_argument("--type",       required=True,  dest="order_type", help="Order type: MARKET, LIMIT, or STOP_LIMIT")
    parser.add_argument("--quantity",   required=True,  help="Order quantity")
    parser.add_argument("--price",      required=False, help="Limit price (required for LIMIT and STOP_LIMIT)")
    parser.add_argument("--stop-price", required=False, dest="stop_price", help="Stop trigger price (required for STOP_LIMIT)")
    return parser.parse_args()


def main():
    logger.info("=" * 60)
    logger.info("Trading Bot Session START")

    args = parse_args()

    # --- Validate inputs ---
    try:
        symbol     = validate_symbol(args.symbol)
        side       = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity   = validate_quantity(args.quantity)

        price = None
        stop_price = None

        if order_type in ("LIMIT", "STOP_LIMIT"):
            if not args.price:
                raise ValidationError(f"--price is required for {order_type} orders.")
            price = validate_price(args.price)

        if order_type == "STOP_LIMIT":
            if not args.stop_price:
                raise ValidationError("--stop-price is required for STOP_LIMIT orders.")
            stop_price = validate_stop_price(args.stop_price)

    except ValidationError as e:
        logger.error(f"Validation error: {e}")
        print(f"\n❌ Validation Error: {e}\n")
        sys.exit(1)

    logger.info(f"Input validated | symbol={symbol} | side={side} | type={order_type} | quantity={quantity} | price={price} | stop_price={stop_price}")

    # --- Load API credentials ---
    api_key    = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        msg = "API credentials not found. Set BINANCE_API_KEY and BINANCE_API_SECRET in your .env file."
        logger.error(msg)
        print(f"\n❌ {msg}\n")
        sys.exit(1)

    # --- Print request summary ---
    print_order_summary(order_type, symbol, side, quantity, price, stop_price)

    # --- Place order ---
    try:
        client = BinanceClient(api_key, api_secret)

        if order_type == "MARKET":
            response = place_market_order(client, symbol, side, quantity)
        elif order_type == "LIMIT":
            response = place_limit_order(client, symbol, side, quantity, price)
        elif order_type == "STOP_LIMIT":
            response = place_stop_limit_order(client, symbol, side, quantity, price, stop_price)

        print_order_response(response)
        logger.info(f"Session END | status=success")

    except BinanceClientError as e:
        logger.error(f"Binance API error: {e}")
        print(f"\n❌ API Error: {e}\n")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        print(f"\n❌ Unexpected error: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
