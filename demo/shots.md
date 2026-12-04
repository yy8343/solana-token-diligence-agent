# Demo Video Shot List — Solana Token Due-Diligence Agent

Total ≈2:27 of narration (366 words @ ~150 wpm); with brief pauses between
shots the edit lands ≈2:35–2:45, safely under the 3:00 cap.
Narration paragraphs are P1–P7 of `script.md`. All on-screen data comes from
a real run — record the terminal against the actual agent and show the real
generated memo (pre-generate one so the 429 data-gap section is present, or
point `SOLANA_RPC_URL` at the public cluster to reproduce it).

| # | Time (approx.) | Visual | Narration | Duration | How to record |
|---|---|---|---|---|---|
| 1 | 0:00–0:16 | **Pain-point montage:** rapid cuts between a block explorer page, a DEX page, the CoinGecko website, and a half-empty spreadsheet; cursor jumping tab to tab | P1 — manual research is slow and fragmented | ~16 s | Screen-record the browser; edit as 3–4 quick cuts (2–4 s each). No typing sounds needed |
| 2 | 0:16–0:32 | **Terminal close-up:** prompt appears, `python3 -m diligence_agent JUP` is typed character by character, Enter | P2 — one command, ticker or contract address | ~16 s | Terminal screen recording at real speed; large font (18–20 pt), dark theme |
| 3 | 0:32–0:58 | **Agent at work:** terminal log scrolls through the calls — CoinGecko Pro API → GeckoTerminal → Solana RPC; overlay three small labels ("CoinGecko Pro API", "GeckoTerminal", "Solana JSON-RPC") as each stage runs | P3 — three data layers | ~26 s | Same terminal recording, sped up 2–4×; add the three labels as text overlays in the editor |
| 4 | 0:58–1:19 | **The memo:** the generated Markdown memo opens (rendered view, e.g. the demo showcase page); slow scroll through the section headers, then a zoom on any table's source column showing the endpoint annotations | P4 — eight sections, every number annotated with its endpoint | ~21 s | Screen-record the rendered memo / showcase page; smooth scroll, one punch-in zoom on the source column |
| 5 | 1:19–1:33 | **Basics & price:** memo §1–2 in frame — market-cap rank #76, market cap ≈$775M, 24h +1.04% / 7d −4.46% rows highlighted | P5 (first half) — real JUP figures | ~14 s | Static screenshot of the memo with a highlight box drawn over the rows; slight slow zoom |
| 6 | 1:33–1:47 | **Security, verified twice:** memo §5 — mint authority / freeze authority rows from Solana RPC (revoked) next to the GeckoTerminal flag rows (none); two checkmarks or split-screen emphasis | P5 (second half) — authorities revoked, dual-source verification | ~14 s | Screenshot of memo §5; highlight the RPC rows, then the GT rows, in sync with "decoded… then cross-checked" |
| 7 | 1:47–2:14 | **Risk & honesty:** memo §7 risk flags — the ⚠️ top-10 holders 64.6% warning; then scroll to §8 Data gaps showing the `getTokenLargestAccounts` HTTP 429 entry | P6 — concentration risk flag; 429 listed as an explicit gap; nothing invented | ~27 s | Screen-record memo scroll from §7 to §8; punch-in on the 64.6% figure and on the 429 line |
| 8 | 2:14–2:27 | **End card:** project title, "Pure Python stdlib · Zero dependencies", the run command, and the credit line "Built for the CoinGecko × Superteam Long Tail Hackathon" with CoinGecko attribution | P7 — zero dependencies; hackathon close | ~13 s | Static end card (build from the showcase page header or a simple title slide); hold 2–3 s after narration ends |

## Production notes

- Record the terminal once at full length (shots 2–3 are the same take,
  shot 3 is the sped-up middle). Use a fresh shell so no paths or keys leak
  into frame — the `.env` file must never be opened on camera.
- If the recording run's live numbers differ from the script (prices move),
  either re-record with updated narration figures or record against the
  saved `examples/JUP_memo.md` run and keep the script's numbers.
- Keep the CoinGecko attribution visible wherever its data is on screen
  (memo footer already carries it; end card repeats it).
- Export ≤3:00, 1080p. Upload unlisted/public per the submission rules
  (YouTube or Loom), then link it in the repo README.
