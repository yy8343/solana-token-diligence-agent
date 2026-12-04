"""GeckoTerminal API client (CoinGecko's keyless onchain data API).

Endpoints used (network = "solana"):
- GET /networks/{network}/tokens/{address}          (onchain price/FDV/market cap)
- GET /networks/{network}/tokens/{address}/pools    (top liquidity pools)
- GET /networks/{network}/tokens/{address}/info     (holder count + distribution,
  mint/freeze authority flags, developer holding -- CoinGecko's indexed view,
  used as the primary holder-concentration source and as a cross-check on
  the raw Solana RPC mint decoding)

Note: the token payload's `total_reserve_in_usd` field has been observed to
return corrupted values, so liquidity is always computed by summing the
reserves of the pools endpoint instead.
"""

from __future__ import annotations

from .config import GT_BASE
from .http import HttpClient


class GeckoTerminalClient:
    def __init__(self):
        self.http = HttpClient(min_interval=2.2)  # keyless GT allows ~30 calls/min

    def token(self, network: str, address: str) -> dict:
        data = self.http.get_json(GT_BASE, f"/networks/{network}/tokens/{address}")
        return data.get("data", {})

    def token_pools(self, network: str, address: str, page: int = 1) -> list[dict]:
        data = self.http.get_json(
            GT_BASE, f"/networks/{network}/tokens/{address}/pools",
            params={"page": page},
        )
        return data.get("data", [])

    def token_info(self, network: str, address: str) -> dict:
        data = self.http.get_json(
            GT_BASE, f"/networks/{network}/tokens/{address}/info")
        return data.get("data", {})
