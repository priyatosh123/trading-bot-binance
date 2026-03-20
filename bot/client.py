import os
import time
import requests
from dotenv import load_dotenv
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from bot.logging_config import setup_logger

load_dotenv()
logger = setup_logger()

MAX_RETRIES = 3
RETRY_DELAY = 2


def get_server_time_offset() -> int:
    """Calculate time difference between local machine and Binance testnet server."""
    try:
        url = "https://testnet.binancefuture.com/fapi/v1/time"
        response = requests.get(url, timeout=5)
        server_time = response.json()["serverTime"]
        local_time = int(time.time() * 1000)
        offset = server_time - local_time
        logger.info(f"Server time offset calculated: {offset}ms")
        return offset
    except Exception as e:
        logger.warning(f"Could not calculate server time offset: {e}. Using 0.")
        return 0


class BinanceFuturesClient:
    def __init__(self):
        api_key = os.getenv("BINANCE_API_KEY")
        api_secret = os.getenv("BINANCE_API_SECRET")

        if not api_key or not api_secret:
            raise EnvironmentError(
                "Missing BINANCE_API_KEY or BINANCE_API_SECRET in .env file"
            )

        # Auto-correct timestamp offset to avoid -1021 errors
        offset = get_server_time_offset()

        self.client = Client(
            api_key=api_key,
            api_secret=api_secret,
            testnet=True,
            requests_params={"timeout": 10}
        )

        # Apply time offset fix
        self.client.timestamp_offset = offset

        logger.info("✅ Binance Futures Testnet client initialized.")

    def ping(self) -> bool:
        """Check if the testnet API is reachable."""
        try:
            self.client.futures_ping()
            logger.info("Ping successful.")
            return True
        except Exception as e:
            logger.error(f"Ping failed: {e}")
            return False

    def get_account_info(self) -> dict:
        """Fetch full futures account info including balances."""
        try:
            return self.client.futures_account()
        except BinanceAPIException as e:
            logger.error(f"Failed to fetch account info: {e}")
            raise

    def get_open_orders(self, symbol: str) -> list:
        """Fetch all open orders for a given symbol."""
        try:
            return self.client.futures_get_open_orders(symbol=symbol.upper())
        except BinanceAPIException as e:
            logger.error(f"Failed to fetch open orders: {e}")
            raise

    def create_order(self, **params) -> dict:
        """Place a futures order with automatic retry on network failure."""
        logger.info(f"Creating order with params: {params}")

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                response = self.client.futures_create_order(**params)
                logger.info(f"Order response: {response}")
                return response

            except BinanceAPIException as e:
                # API errors are deterministic — do not retry
                logger.error(f"Binance API Error: {e}")
                raise

            except BinanceRequestException as e:
                logger.warning(f"Network error on attempt {attempt}/{MAX_RETRIES}: {e}")
                if attempt < MAX_RETRIES:
                    time.sleep(RETRY_DELAY)
                else:
                    logger.error("Max retries reached. Order failed.")
                    raise

            except Exception as e:
                logger.error(f"Unexpected error: {e}")
                raise
