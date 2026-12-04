"""CLI entry point.

Usage:
    python -m diligence_agent JUP
    python -m diligence_agent JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN --out memo.md
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .analyze import run_diligence
from .config import Settings
from .memo import render_memo


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="diligence_agent",
        description="Solana token due-diligence agent (CoinGecko x Superteam Long Tail Hackathon)",
    )
    parser.add_argument("query", help="Token ticker/name (e.g. JUP) or Solana contract address")
    parser.add_argument("--out", help="Write the memo to this Markdown file as well")
    args = parser.parse_args(argv)

    print(f"[agent] running due diligence for: {args.query}", file=sys.stderr)
    report = run_diligence(args.query, Settings())
    memo = render_memo(report)

    if args.out:
        Path(args.out).write_text(memo, encoding="utf-8")
        print(f"[agent] memo written to {args.out}", file=sys.stderr)
    print(memo)
    # Exit non-zero only when we could not even resolve the token.
    return 0 if report.coin_id else 2


if __name__ == "__main__":
    raise SystemExit(main())
