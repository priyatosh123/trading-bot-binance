from bot.client import BinanceFuturesClient
from bot.validators import validate_inputs
from bot.logging_config import setup_logger

logger = setup_logger()


def place_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float = None,
    stop_price: float = None,
) -> dict:
    symbol = symbol.upper()
    side = side.upper()
    order_type = order_type.upper()

    validate_inputs(symbol, side, order_type, quantity, price, stop_price)

    params = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
    }

    if order_type == "LIMIT":
        params["price"] = price
        params["timeInForce"] = "GTC"

    elif order_type == "STOP_MARKET":
        params["stopPrice"] = stop_price

    elif order_type == "STOP_LIMIT":
        params["price"] = price
        params["stopPrice"] = stop_price
        params["timeInForce"] = "GTC"

    logger.info(
        f"Placing {order_type} {side} | {symbol} | qty={quantity}"
        + (f" | price={price}" if price else "")
        + (f" | stopPrice={stop_price}" if stop_price else "")
    )

    client = BinanceFuturesClient()
    return client.create_order(**params)


def format_response(response: dict) -> dict:
    return {
        "orderId": response.get("orderId", "N/A"),
        "symbol": response.get("symbol", "N/A"),
        "status": response.get("status", "N/A"),
        "side": response.get("side", "N/A"),
        "type": response.get("type", "N/A"),
        "origQty": response.get("origQty", "N/A"),
        "executedQty": response.get("executedQty", "N/A"),
        "avgPrice": response.get("avgPrice", "N/A"),
        "price": response.get("price", "N/A"),
        "stopPrice": response.get("stopPrice", "N/A"),
    }


def print_order_result(request_params: dict, response: dict, success: bool = True):
    summary = format_response(response)
    icon = "✅" if success else "❌"

    print("\n" + "═" * 55)
    print("  📋 ORDER REQUEST")
    print("═" * 55)
    for k, v in request_params.items():
        print(f"  {k:<16}: {v}")

    print("\n" + "═" * 55)
    print(f"  {icon}  ORDER RESPONSE")
    print("═" * 55)
    for k, v in summary.items():
        print(f"  {k:<16}: {v}")

    status = summary.get("status", "")
    if status == "FILLED":
        print("\n  🎯 Order FILLED immediately")
    elif status == "NEW":
        print("\n  🕐 Order placed and OPEN on the book")
    elif status == "EXPIRED":
        print("\n  ⚠️ Order EXPIRED")
    print("═" * 55 + "\n")
