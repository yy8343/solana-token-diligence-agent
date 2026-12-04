"""Markdown memo rendering.

Every number in the memo carries its source endpoint in the 来源 column.
Sections with no data are rendered as explicit gap statements, never
silently dropped.
"""

from __future__ import annotations

from .analyze import Fact, Report, fmt_pct, fmt_usd


def _fact_table(facts: list[Fact]) -> str:
    if not facts:
        return "_（无数据，见数据缺口一节）_\n"
    lines = ["| 项目 | 数值 | 来源 |", "|---|---|---|"]
    for f in facts:
        value = f.value.replace("|", "\\|")
        lines.append(f"| {f.label} | {value} | {f.source} |")
    return "\n".join(lines) + "\n"


def render_memo(report: Report) -> str:
    r = report
    out: list[str] = []
    title = f"{r.name} ({r.symbol})" if r.name else r.query
    out.append(f"# 代币尽调备忘：{title}\n")
    out.append(f"- 查询输入：`{r.query}`")
    if r.coin_id:
        out.append(f"- CoinGecko ID：`{r.coin_id}`")
    if r.address:
        out.append(f"- Solana 合约地址：`{r.address}`")
    out.append(f"- 生成时间：{r.generated_at}")
    out.append(f"- CoinGecko 通道：{r.coingecko_mode}")
    out.append("- 数据来源：CoinGecko API、GeckoTerminal API、Solana JSON-RPC（逐项标注于各表）\n")
    out.append("> 本备忘由自动化尽调 agent 生成，所有数字均标注来源端点；"
               "「初步风险标记」为规则启发式提示，不构成投资建议。\n")

    out.append("## 1. 基本信息\n")
    out.append(_fact_table(r.basics))

    out.append("## 2. 价格表现\n")
    out.append(_fact_table(r.price))

    out.append("## 3. 流动性（Solana 链上）\n")
    out.append(_fact_table(r.liquidity))
    if r.pools:
        out.append("**主要流动性池（按储备排序，前 5）**\n")
        lines = ["| 池子 | DEX | 储备 (USD) | 24h 成交量 (USD) | 创建日期 | 来源 |",
                 "|---|---|---|---|---|---|"]
        for p in r.pools:
            lines.append(
                f"| {p['name']} | {p['dex']} | {fmt_usd(p['reserve'])} | "
                f"{fmt_usd(p['volume_h24'])} | {p['created_at'] or '—'} | "
                "GeckoTerminal GET /networks/solana/tokens/{address}/pools |")
        out.append("\n".join(lines) + "\n")

    out.append("## 4. 持有人集中度\n")
    out.append(_fact_table(r.holders))
    if r.top_accounts:
        out.append("**最大代币账户（前 5）**\n")
        lines = ["| 账户 | 持仓量 | 占总供给 | 来源 |", "|---|---|---|---|"]
        for a in r.top_accounts:
            lines.append(
                f"| `{a['address']}` | {a['amount']:,.2f} | {a['share']:.2f}% | "
                "Solana RPC getTokenLargestAccounts |")
        out.append("\n".join(lines) + "\n")

    out.append("## 5. 安全标记（合约权限）\n")
    out.append(_fact_table(r.security))

    out.append("## 6. 同类对比\n")
    if r.peers:
        out.append(f"类别：**{r.peer_category}**（按市值排序，本币以 ★ 标示）\n")
        lines = ["| 代币 | 价格 | 市值 | 24h 成交量 | 24h 涨跌 | 7d 涨跌 | 来源 |",
                 "|---|---|---|---|---|---|---|"]
        for p in r.peers:
            star = " ★" if p["is_self"] else ""
            lines.append(
                f"| {p['name']} ({p['symbol']}){star} | {fmt_usd(p['price'])} | "
                f"{fmt_usd(p['market_cap'])} | {fmt_usd(p['volume_24h'])} | "
                f"{fmt_pct(p['chg_24h'])} | {fmt_pct(p['chg_7d'])} | "
                "CoinGecko GET /coins/markets?category=... |")
        out.append("\n".join(lines) + "\n")
    else:
        out.append("_（无数据，见数据缺口一节）_\n")

    out.append("## 7. 初步风险标记（规则启发式）\n")
    if r.risk_flags:
        for flag in r.risk_flags:
            out.append(f"- {flag}")
        out.append("")
    else:
        out.append("_（本次未触发规则标记，或关键数据缺失无法判断）_\n")

    out.append("## 8. 数据缺口与说明\n")
    if r.gaps:
        for gap in r.gaps:
            out.append(f"- {gap}")
        out.append("")
    else:
        out.append("_（本次无数据缺口）_\n")

    out.append("## 附：本次实际调用的端点\n")
    for ep in r.endpoints:
        out.append(f"- `{ep}`")
    out.append("")
    out.append("---")
    out.append("数据来源：CoinGecko (https://www.coingecko.com)、GeckoTerminal (https://www.geckoterminal.com)、Solana JSON-RPC。")
    return "\n".join(out)
