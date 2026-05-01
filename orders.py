"""
Order placement logic for Binance Futures Testnet.
Supports MARKET, LIMIT, and STOP_LIMIT orders.
"""

from bot.client import BinanceClient
from bot.logging_config import setup_logger

logger = setup_logger()


def place_market_order(client: BinanceClient, symbol: str, side: str, quantity: float) -> dict:
    """Place a MARKET order."""
    params = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": quantity,
    }
    logger.info(f"Placing MARKET order | symbol={symbol} | side={side} | quantity={quantity}")
    result = client.place_order(params)
    logger.info(f"MARKET order placed successfully | orderId={result.get('orderId')} | status={result.get('status')}")
    return result


def place_limit_order(client: BinanceClient, symbol: str, side: str, quantity: float, price: float) -> dict:
    """Place a LIMIT order (GTC - Good Till Cancel)."""
    params = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": quantity,
        "price": price,
        "timeInForce": "GTC",
    }
    logger.info(f"Placing LIMIT order | symbol={symbol} | side={side} | quantity={quantity} | price={price}")
    result = client.place_order(params)
    logger.info(f"LIMIT order placed successfully | orderId={result.get('orderId')} | status={result.get('status')}")
    return result


def place_stop_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float
) -> dict:
    """Place a STOP_LIMIT order (bonus order type)."""
    params = {
        "symbol": symbol,
        "side": side,
        "type": "STOP",
        "quantity": quantity,
        "price": price,
        "stopPrice": stop_price,
        "timeInForce": "GTC",
    }
    logger.info(
        f"Placing STOP_LIMIT order | symbol={symbol} | side={side} | "
        f"quantity={quantity} | price={price} | stopPrice={stop_price}"
    )
    result = client.place_order(params)
    logger.info(
        f"STOP_LIMIT order placed successfully | orderId={result.get('orderId')} | status={result.get('status')}"
    )
    return result


def print_order_summary(order_type: str, symbol: str, side: str, quantity: float, price: float = None, stop_price: float = None):
    """Print a clean order request summary before placing."""
    print("\n" + "=" * 50)
    print("  ORDER REQUEST SUMMARY")
    print("=" * 50)
    print(f"  Type     : {order_type}")
    print(f"  Symbol   : {symbol}")
    print(f"  Side     : {side}")
    print(f"  Quantity : {quantity}")
    if price:
        print(f"  Price    : {price}")
    if stop_price:
        print(f"  Stop     : {stop_price}")
    print("=" * 50 + "\n")


def print_order_response(response: dict):
    """Print clean order response details."""
    print("\n" + "=" * 50)
    print("  ORDER RESPONSE")
    print("=" * 50)
    print(f"  Order ID     : {response.get('orderId', 'N/A')}")
    print(f"  Symbol       : {response.get('symbol', 'N/A')}")
    print(f"  Status       : {response.get('status', 'N/A')}")
    print(f"  Side         : {response.get('side', 'N/A')}")
    print(f"  Type         : {response.get('type', 'N/A')}")
    print(f"  Quantity     : {response.get('origQty', 'N/A')}")
    print(f"  Executed Qty : {response.get('executedQty', 'N/A')}")
    avg_price = response.get('avgPrice') or response.get('price', 'N/A')
    print(f"  Avg Price    : {avg_price}")
    print("=" * 50)
    print("  ✅ Order placed successfully!")
    print("=" * 50 + "\n")
