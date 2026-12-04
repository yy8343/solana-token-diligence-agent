"""Solana JSON-RPC client (stdlib only).

Used for the two things aggregators do not reliably expose keyless:
- Mint account parsing: mint authority / freeze authority / supply / decimals
  (the token's core security flags), decoded from the raw SPL mint layout.
- getTokenLargestAccounts: the top-20 token accounts, used to compute
  holder concentration as a share of total supply.

Caveat (also printed in every memo): largest *accounts* are not distinct
humans -- exchange wallets, liquidity pools and vesting contracts all appear.
"""

from __future__ import annotations

import base64
import struct

from .config import Settings
from .http import HttpClient, HttpError

_B58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def base58_encode(raw: bytes) -> str:
    n = int.from_bytes(raw, "big")
    out = ""
    while n > 0:
        n, rem = divmod(n, 58)
        out = _B58_ALPHABET[rem] + out
    leading = len(raw) - len(raw.lstrip(b"\x00"))
    return "1" * leading + (out or "1" if raw else "")


def _parse_c_option_pubkey(data: bytes, offset: int) -> str | None:
    """Parse a COption<Pubkey>: u32 tag (0=None, 1=Some) + 32-byte pubkey."""
    (tag,) = struct.unpack_from("<I", data, offset)
    if tag == 0:
        return None
    return base58_encode(data[offset + 4: offset + 36])


class SolanaRpcClient:
    def __init__(self, settings: Settings):
        self.url = settings.solana_rpc_url
        # The public cluster rate-limits heavier methods (notably
        # getTokenLargestAccounts) aggressively, so this client retries
        # more patiently than the others.
        self.http = HttpClient(min_interval=2.0, timeout=75.0,
                               max_attempts=6, base_delay=5.0)

    def _rpc(self, method: str, params: list):
        payload = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
        data = self.http.post_json(self.url, payload)
        if "error" in data:
            raise HttpError(f"RPC error in {method}: {data['error']}")
        return data.get("result")

    def get_mint_info(self, mint_address: str) -> dict:
        """Decode the SPL token mint account (82-byte base layout)."""
        result = self._rpc("getAccountInfo", [mint_address, {"encoding": "base64"}])
        value = (result or {}).get("value")
        if not value:
            raise HttpError(f"mint account not found: {mint_address}")
        raw = base64.b64decode(value["data"][0])
        if len(raw) < 82:
            raise HttpError(f"mint account too short ({len(raw)} bytes), cannot parse")
        (supply,) = struct.unpack_from("<Q", raw, 36)
        return {
            "mint_authority": _parse_c_option_pubkey(raw, 0),
            "freeze_authority": _parse_c_option_pubkey(raw, 46),
            "supply_raw": supply,
            "decimals": raw[44],
            "is_initialized": bool(raw[45]),
            "owner_program": value.get("owner"),
            "account_data_len": len(raw),
        }

    def get_token_supply(self, mint_address: str) -> dict:
        result = self._rpc("getTokenSupply", [mint_address])
        value = (result or {}).get("value", {})
        return {
            "amount_raw": int(value.get("amount", 0)),
            "decimals": value.get("decimals"),
            "ui_amount": value.get("uiAmount"),
        }

    def get_largest_accounts(self, mint_address: str) -> list[dict]:
        result = self._rpc(
            "getTokenLargestAccounts", [mint_address, {"commitment": "finalized"}]
        )
        return (result or {}).get("value", [])
