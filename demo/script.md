# Demo Video Narration Script — Solana Token Due-Diligence Agent

- **Length:** 366 words · ≈2:26 at 150 wpm · ≈2:37 at 140 wpm (target ≈2:30, hard cap 3:00)
- **Source of facts:** `README.md` and a real run, `examples/JUP_memo.md` (generated 2026-12-04 via CoinGecko Pro API with the hackathon Analyst key). All figures below are from that memo — re-run before recording and update numbers if they moved.
- **Drafting:** first draft by Gemini (gemini-3-flash-preview), fact-checked and edited against the memo (see git history / shots.md notes).

---

Researching a Solana token by hand is slow, fragmented work. It means hopping between block explorers, DEX pages and dashboards, copying numbers into a spreadsheet by hand — and still risking that you miss the risks that actually matter.

The Solana Token Due-Diligence Agent replaces all of that with a single terminal command: python3 -m diligence_agent JUP. A ticker, or a full contract address — either works. One command, and the agent starts a live, multi-source audit of the token.

It queries three data layers. The CoinGecko Pro API provides the token profile, market cap, price history and a same-category peer comparison. GeckoTerminal adds the onchain side: liquidity pools — the five largest hold about 2.8 million dollars in reserves — and holder statistics. And the agent talks to Solana directly over JSON-RPC, decoding the token's mint account itself: no middleman, straight from the chain.

About a minute later, the output is a structured Markdown memo with eight sections: basics, price performance, liquidity, holder concentration, security flags, peer comparison, risk flags and data gaps. What makes it different: every single number is annotated with the exact API endpoint it came from. Every figure has an audit trail.

In this real run on JUP, the agent found a market-cap rank of 76 and a market cap of about 775 million dollars, with the price up 1 percent in 24 hours and down 4.5 percent over seven days. It verified that both the mint authority and the freeze authority are revoked — verified twice: decoded from the raw mint account on Solana, then cross-checked against GeckoTerminal's indexed flags.

It also flags risk where the data points to it. Across more than 825 thousand holders, the top 10 control 64.6 percent of JUP — flagged as a concentration risk. And the agent is honest about what it could not get: when the public Solana RPC rate-limited one call with an HTTP 429, the memo lists that as an explicit data gap. Nothing is estimated. Nothing is invented.

The whole agent is pure Python standard library — zero dependencies, nothing to install. Built for the CoinGecko x Superteam Long Tail Hackathon: due diligence where every number can show its source.

---

## Delivery notes

- Pace: calm, confident demo narration (~140–150 wpm). Pause briefly at each paragraph break — the shot changes land there.
- Stress the three beats: "annotated with the exact API endpoint", "verified twice", "Nothing is estimated. Nothing is invented."
- Say the command naturally ("python three, dash m, diligence agent, J U P") or let the terminal visual carry it while the voice says "a single terminal command".
- Figures are spoken rounded ($775M, 64.6%, 825 thousand) to match the memo's exact values ($775,233,831 · 64.65% · 825,252 holders).
