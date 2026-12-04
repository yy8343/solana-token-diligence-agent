"""CoinGecko API client (public keyless, or Pro when a key is configured).

Endpoints used:
- GET /search                                   (resolve ticker/name -> coin id)
- GET /coins/{id}                               (profile + market data + categories)
- GET /coins/solana/contract/{address}          (resolve contract address -> coin id)
- GET /coins/categories/list                    (category name -> category id)
- GET /coins/markets?category=...               (same-category peer comparison)

The keyless public API is rate-limited (~5-15 calls/min), so this client
enforces a conservative minimum interval between calls.
"""

from __future__ import annotations

from .config import Settings
from .http import HttpClient


class CoinGeckoClient:
    def __init__(self, settings: Settings):
        self.settings = settings
        # Keyless public API: keep >=6.5s between calls. Pro keys allow more.
        interval = 1.2 if settings.coingecko_api_key else 6.5
        self.http = HttpClient(min_interval=interval)

    def _get(self, path: str, params: dict | None = None):
        return self.http.get_json(
            self.settings.coingecko_base, path,
            params=params, headers=self.settings.coingecko_headers,
        )

    def search(self, query: str) -> list[dict]:
        data = self._get("/search", {"query": query})
        return data.get("coins", [])

    def coin(self, coin_id: str) -> dict:
        return self._get(f"/coins/{coin_id}", {
            "localization": "false",
            "tickers": "false",
            "market_data": "true",
            "community_data": "false",
            "developer_data": "false",
            "sparkline": "false",
        })

    def coin_by_solana_contract(self, address: str) -> dict:
        return self._get(f"/coins/solana/contract/{address}", {
            "localization": "false",
            "tickers": "false",
            "market_data": "true",
            "community_data": "false",
            "developer_data": "false",
            "sparkline": "false",
        })

    def categories_list(self) -> list[dict]:
        return self._get("/coins/categories/list")

    def category_markets(self, category_id: str, per_page: int = 12) -> list[dict]:
        return self._get("/coins/markets", {
            "vs_currency": "usd",
            "category": category_id,
            "order": "market_cap_desc",
            "per_page": per_page,
            "page": 1,
            "sparkline": "false",
            "price_change_percentage": "24h,7d",
        })
