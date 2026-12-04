"""Configuration: .env loading and endpoint selection.

Design rule: if COINGECKO_API_KEY is present in the environment (or in a
local .env file), the CoinGecko client talks to the Pro API host and sends
the key as a header. Without a key it degrades to the keyless public API.
No key is ever hard-coded anywhere in this repository.
"""

from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

CG_PUBLIC_BASE = "https://api.coingecko.com/api/v3"
CG_PRO_BASE = "https://pro-api.coingecko.com/api/v3"
GT_BASE = "https://api.geckoterminal.com/api/v2"
DEFAULT_SOLANA_RPC = "https://api.mainnet-beta.solana.com"


def _load_dotenv() -> None:
    """Minimal .env loader (stdlib only). Real environment wins over .env."""
    for candidate in (Path.cwd() / ".env", PROJECT_ROOT / ".env"):
        if not candidate.is_file():
            continue
        for line in candidate.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key, value = key.strip(), value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value
        break


class Settings:
    def __init__(self) -> None:
        _load_dotenv()
        self.coingecko_api_key = os.environ.get("COINGECKO_API_KEY", "").strip()
        self.solana_rpc_url = (
            os.environ.get("SOLANA_RPC_URL", "").strip() or DEFAULT_SOLANA_RPC
        )

    @property
    def coingecko_base(self) -> str:
        return CG_PRO_BASE if self.coingecko_api_key else CG_PUBLIC_BASE

    @property
    def coingecko_headers(self) -> dict:
        if self.coingecko_api_key:
            return {"x-cg-pro-api-key": self.coingecko_api_key}
        return {}

    @property
    def coingecko_mode(self) -> str:
        return "pro-api (key from .env)" if self.coingecko_api_key else "public (keyless)"
