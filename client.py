"""
Binance Futures Testnet API client.
Handles authentication, request signing, and raw HTTP calls.
"""

import hashlib
import hmac
import time
from urllib.parse import urlencode

import requests

from bot.logging_config import setup_logger

BASE_URL = "https://testnet.binancefuture.com"

logger = setup_logger()


class BinanceClientError(Exception):
    pass


class BinanceClient:
    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise BinanceClientError("API key and secret must not be empty.")
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        })

    def _sign(self, params: dict) -> dict:
        """Append HMAC-SHA256 signature to params."""
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        params["signature"] = signature
        return params

    def _post(self, endpoint: str, params: dict) -> dict:
        """Sign and POST to a private endpoint."""
        signed_params = self._sign(params)
        url = f"{BASE_URL}{endpoint}"

        logger.debug(f"POST {url} | params={self._safe_params(signed_params)}")

        try:
            response = self.session.post(url, data=signed_params, timeout=10)
        except requests.exceptions.ConnectionError:
            raise BinanceClientError("Network error: Could not connect to Binance Testnet. Check your internet connection.")
        except requests.exceptions.Timeout:
            raise BinanceClientError("Request timed out. Binance Testnet did not respond in time.")
        except requests.exceptions.RequestException as e:
            raise BinanceClientError(f"Unexpected network error: {e}")

        logger.debug(f"Response HTTP {response.status_code} | body={response.text[:500]}")

        try:
            data = response.json()
        except Exception:
            raise BinanceClientError(f"Non-JSON response from API: {response.text[:200]}")

        if response.status_code != 200:
            code = data.get("code", response.status_code)
            msg = data.get("msg", "Unknown error")
            raise BinanceClientError(f"API error {code}: {msg}")

        return data

    def _get(self, endpoint: str, params: dict = None) -> dict:
        """GET from a public endpoint."""
        url = f"{BASE_URL}{endpoint}"
        logger.debug(f"GET {url} | params={params}")
        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise BinanceClientError(f"Network error: {e}")

    def place_order(self, params: dict) -> dict:
        """Place a futures order."""
        return self._post("/fapi/v1/order", params)

    def get_exchange_info(self) -> dict:
        """Fetch exchange info (public endpoint, used for symbol validation)."""
        return self._get("/fapi/v1/exchangeInfo")

    @staticmethod
    def _safe_params(params: dict) -> dict:
        """Redact signature for logging."""
        safe = dict(params)
        if "signature" in safe:
            safe["signature"] = "***"
        return safe
