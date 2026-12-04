# Solana Token Due-Diligence Agent

An autonomous research agent that produces a **data-grounded due-diligence
memo** for any Solana token. Give it a ticker (`JUP`) or a contract address,
and it collects market data, onchain liquidity, holder concentration and
contract security flags — then writes a Markdown memo in which **every
number is annotated with the exact API endpoint it came from**. Anything it
could not fetch is reported as an explicit data gap; nothing is estimated
or invented.

Built for the **CoinGecko × Superteam Long Tail Hackathon (AI Agents
track)**, from 1 Dec 2026. Pure Python 3 standard library — zero
dependencies, nothing to `pip install`.

## Quick start

```bash
# 1. (Optional) configure keys
cp .env.example .env        # then edit .env if you have a CoinGecko key

# 2. Run a due-diligence pass
python3 -m diligence_agent JUP
python3 -m diligence_agent JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN --out memo.md
```

A full keyless run takes roughly a minute: the free public APIs are
rate-limited, so the agent throttles itself and retries with backoff.

See [`examples/JUP_memo.md`](examples/JUP_memo.md) for a complete sample
memo — the current version was generated with the complimentary Analyst key
against the CoinGecko Pro API (the channel is recorded in the memo header).

## What the memo covers

| Section | Contents |
|---|---|
| Basics | Name, symbol, market-cap rank, price, market cap, FDV, supplies, categories |
| Price performance | 24h / 7d / 30d changes, 24h range, ATH / ATL with dates |
| Liquidity | Onchain price & volume, top-5 pools by reserve (DEX, reserve, 24h volume) |
| Holder concentration | Holder count and top-10/20/40 distribution (GeckoTerminal indexed data), plus top-1 / 5 / 10 / 20 token-account shares of total supply from Solana RPC |
| Security flags | Mint authority and freeze authority status, decoded from the mint account and cross-checked against GeckoTerminal's indexed flags |
| Peer comparison | Same-category tokens (price, market cap, volume, 24h/7d changes) |
| Risk flags | Simple rule-based heuristics derived from the collected facts |
| Data gaps | Every datum that could not be fetched, with the reason |

## Configuration (.env)

Copy `.env.example` to `.env`. Both variables are optional:

- `COINGECKO_API_KEY` — leave empty to use the keyless public API
  (`api.coingecko.com`). If set (e.g. the complimentary Analyst key issued
  to hackathon builders), the agent automatically switches to
  `pro-api.coingecko.com` and sends the key as the `x-cg-pro-api-key`
  header. **Never commit a real key** — `.env` is git-ignored and only
  `.env.example` (with empty values) lives in this repo.
- `SOLANA_RPC_URL` — Solana JSON-RPC endpoint for mint/holder queries.
  Defaults to the public mainnet-beta cluster endpoint.

## How CoinGecko API is used

CoinGecko data is the backbone of the memo:

- **CoinGecko REST API** (`/search`, `/coins/{id}`,
  `/coins/solana/contract/{address}`) resolves the user's ticker or
  contract address and provides the token profile, categories, market cap,
  FDV, supplies, price performance (24h/7d/30d), ATH/ATL and all-market
  volume.
- **CoinGecko REST API** (`/coins/categories/list`, `/coins/markets`)
  builds the same-category peer comparison table.
- **GeckoTerminal API** (CoinGecko's onchain data API,
  `/networks/solana/tokens/{address}`, `.../pools` and `.../info`)
  provides onchain price/volume, the DEX liquidity-pool breakdown, and
  indexed holder statistics (holder count, top-holder distribution,
  authority flags) for Solana tokens.
- When an Analyst key is configured, the same calls run against the
  CoinGecko Pro API host with higher rate limits.

All figures in the generated memo are attributed to CoinGecko /
GeckoTerminal / Solana RPC per figure, following CoinGecko's attribution
guidance.

## How Solana is used

Solana is not just the token's home chain here — the agent reads the chain
directly through **Solana JSON-RPC**:

- `getAccountInfo` on the mint account, decoded locally against the SPL
  Token mint layout, yields the **mint authority** and **freeze authority**
  (revoked or still active — the token's core security flags), plus supply
  and decimals.
- `getTokenSupply` gives the authoritative onchain total supply.
- `getTokenLargestAccounts` returns the top-20 token accounts; the agent
  converts them into holder-concentration shares of total supply (with the
  caveat, printed in the memo, that large accounts include exchanges,
  pools and vesting contracts — they are accounts, not distinct humans).
  Note: the public cluster rate-limits this method per-method, so on a
  shared connection it can occasionally gap out (the memo says so when it
  happens); pointing `SOLANA_RPC_URL` at a dedicated endpoint removes the
  issue. The GeckoTerminal holder distribution is collected independently
  and is unaffected.

## Project layout

```
diligence_agent/
  config.py         .env loading, Pro-vs-public endpoint selection
  http.py           urllib client: throttling, backoff, redirect handling
  coingecko.py      CoinGecko REST client
  geckoterminal.py  GeckoTerminal onchain client
  solana.py         Solana JSON-RPC client + SPL mint decoder
  analyze.py        resolution, section collection, gap tracking, risk rules
  memo.py           Markdown memo rendering (per-figure source attribution)
  cli.py            command-line entry point
examples/           sample memos generated by real runs
```

## Status / roadmap

v0 (this repo): CLI agent, keyless-first with automatic Pro-API upgrade
when a key is configured; full memo with provenance. A demo showcase page
renders the JUP memo (Space: Solana Token Due-Diligence Agent — Demo).
Demo video (2:44, public): https://www.youtube.com/watch?v=Dt82nxSfzAs
Next: enable CoinGecko onchain holder endpoints under the
Analyst key, scheduled monitoring mode (re-run and diff memos).

## Disclaimer

The memo is an automated research aid. Its "risk flags" are simple
heuristics over public data, not investment advice.
