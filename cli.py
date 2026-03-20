import argparse
import sys
from bot.orders import place_order, print_order_result
from bot.logging_config import setup_logger

logger = setup_logger()

# ANSI color codes for terminal
RED   = "\033[91m"
GREEN = "\033[92m"
YELLOW= "\033[93m"
CYAN  = "\033[96m"
RESET = "\033[0m"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description=f"{CYAN}🤖 Binance Futures Testnet Trading Bot{RESET}",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="""
Examples:
  Market BUY:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  Limit SELL:
    python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500

  Stop-Limit SELL (Bonus):
    python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --stop-price 84000 --price 83500
        """
    )

    parser.add_argument("--symbol",     required=True,
                        help="Trading pair (e.g. BTCUSDT, ETHUSDT)")
    parser.add_argument("--side",       required=True,
                        choices=["BUY", "SELL"],
                        help="Order direction")
    parser.add_argument("--type",       required=True,
                        dest="order_type",
                        choices=["MARKET", "LIMIT", "STOP_MARKET", "STOP_LIMIT"],
                        help="Order type\n  STOP_LIMIT = Bonus order type ⭐")
    parser.add_argument("--quantity",   required=True, type=float,
                        help="Number of contracts/units")
    parser.add_argument("--price",      type=float, default=None,
                        help="Limit price (required for LIMIT and STOP_LIMIT)")
    parser.add_argument("--stop-price", type=float, default=None,
                        dest="stop_price",
                        help="Stop trigger price (for STOP_MARKET / STOP_LIMIT)")
    return parser


def main():
    parser = build_parser()

    # Show help if no args given — friendly UX
    if len(sys.argv) == 1:
        parser.print_help()
        print(f"\n{YELLOW}Tip: Run with --help to see all options.{RESET}\n")
        sys.exit(0)

    args = parser.parse_args()

    request_params = {
        "symbol":     args.symbol.upper(),
        "side":       args.side,
        "order_type": args.order_type,
        "quantity":   args.quantity,
        "price":      args.price or "N/A",
        "stop_price": args.stop_price or "N/A",
    }

    print(f"\n{CYAN}📡 Connecting to Binance Futures Testnet...{RESET}")

    try:
        logger.info(
            f"CLI → {args.order_type} {args.side} {args.symbol} qty={args.quantity}"
        )
        response = place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )

        print_order_result(request_params, response, success=True)
        print(f"{GREEN}✅ Order placed successfully!{RESET}\n")
        logger.info(
            f"SUCCESS | orderId={response.get('orderId')} | status={response.get('status')}"
        )

    except ValueError as e:
        logger.error(f"Validation failed: {e}")
        print(f"\n{RED}❌ Validation Error:{RESET}\n  {e}\n")
        sys.exit(1)

    except Exception as e:
        logger.error(f"Order failed: {e}")
        print(f"\n{RED}❌ Order Failed:{RESET} {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
