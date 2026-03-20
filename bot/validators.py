VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET", "STOP_LIMIT"}

# Known futures pairs with their quantity precision (decimal places)
SYMBOL_PRECISION = {
    "BTCUSDT": 3,
    "ETHUSDT": 3,
    "BNBUSDT": 2,
    "SOLUSDT": 0,
    "DOGEUSDT": 0,
}


def validate_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float = None,
    stop_price: float = None,
):
    errors = []
    symbol = symbol.upper()
    side = side.upper()
    order_type = order_type.upper()

    if not symbol.endswith("USDT") or len(symbol) < 6:
        errors.append(
            f"Symbol '{symbol}' looks invalid. Expected format: BTCUSDT, ETHUSDT, etc."
        )

    if side not in VALID_SIDES:
        errors.append(f"Side must be BUY or SELL. Got: '{side}'")

    if order_type not in VALID_ORDER_TYPES:
        errors.append(
            f"Order type must be one of {VALID_ORDER_TYPES}. Got: '{order_type}'"
        )

    if quantity <= 0:
        errors.append("Quantity must be a positive number greater than 0.")

    if order_type == "LIMIT":
        if price is None or price <= 0:
            errors.append("LIMIT orders require a valid --price > 0.")

    if order_type == "STOP_LIMIT":
        if stop_price is None or stop_price <= 0:
            errors.append("STOP_LIMIT orders require a valid --stop-price > 0.")
        if price is None or price <= 0:
            errors.append("STOP_LIMIT orders require a valid --price (limit price) > 0.")

    if order_type == "STOP_MARKET":
        if stop_price is None or stop_price <= 0:
            errors.append("STOP_MARKET orders require a valid --stop-price > 0.")

    # Cross-check price sanity
    if price and stop_price:
        if side == "BUY" and stop_price >= price:
            errors.append(
                "For BUY STOP_LIMIT: stop price should be below the limit price."
            )
        if side == "SELL" and stop_price <= price:
            errors.append(
                "For SELL STOP_LIMIT: stop price should be above the limit price."
            )

    if errors:
        raise ValueError("\n  ".join(errors))
