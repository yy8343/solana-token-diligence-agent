"""Due-diligence orchestration.

Resolves a user query (ticker / name / Solana contract address) to a token,
collects every section from the data clients, and records -- for every
number -- the exact endpoint it came from. Any failed or unavailable datum
becomes an explicit entry in `gaps`; nothing is ever estimated or invented.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timezone

from .coingecko import CoinGeckoClient
from .config import Settings
from .geckoterminal import GeckoTerminalClient
from .http import HttpError
from .solana import SolanaRpcClient

CG = "CoinGecko"
GT = "GeckoTerminal"
RPC = "Solana RPC"

_ADDRESS_RE = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$")
_SKIP_CATEGORY_WORDS = ("Index", "Ecosystem", "Made in")


@dataclass
class Fact:
    label: str
    value: str
    source: str


@dataclass
class Report:
    query: str
    name: str = ""
    symbol: str = ""
    coin_id: str = ""
    address: str | None = None
    generated_at: str = ""
    basics: list[Fact] = field(default_factory=list)
    price: list[Fact] = field(default_factory=list)
    liquidity: list[Fact] = field(default_factory=list)
    pools: list[dict] = field(default_factory=list)
    holders: list[Fact] = field(default_factory=list)
    top_accounts: list[dict] = field(default_factory=list)
    security: list[Fact] = field(default_factory=list)
    peer_category: str = ""
    peers: list[dict] = field(default_factory=list)
    risk_flags: list[str] = field(default_factory=list)
    gaps: list[str] = field(default_factory=list)
    endpoints: list[str] = field(default_factory=list)
    coingecko_mode: str = ""


# ---------- formatting helpers ----------

def fmt_usd(v) -> str:
    if v is None:
        return "—"
    v = float(v)
    if v >= 1:
        return f"${v:,.2f}"
    if v == 0:
        return "$0"
    return f"${v:,.6f}".rstrip("0").rstrip(".")


def fmt_num(v) -> str:
    if v is None:
        return "—"
    v = float(v)
    if abs(v) >= 1000:
        return f"{v:,.0f}"
    return f"{v:,.4f}".rstrip("0").rstrip(".")


def fmt_pct(v, signed: bool = True) -> str:
    if v is None:
        return "—"
    v = float(v)
    return f"{v:+.2f}%" if signed else f"{v:.2f}%"


def _short_err(exc: Exception) -> str:
    msg = str(exc)
    return msg if len(msg) <= 160 else msg[:157] + "..."


# ---------- main entry ----------

def run_diligence(query: str, settings: Settings | None = None) -> Report:
    settings = settings or Settings()
    cg = CoinGeckoClient(settings)
    gt = GeckoTerminalClient()
    rpc = SolanaRpcClient(settings)

    report = Report(query=query)
    report.generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    report.coingecko_mode = settings.coingecko_mode

    coin = _resolve(cg, gt, query, report)
    if coin is None:
        report.endpoints = _collect_endpoints(cg, gt, rpc)
        return report

    report.coin_id = coin.get("id", "")
    report.name = coin.get("name", "")
    report.symbol = (coin.get("symbol") or "").upper()
    platforms = coin.get("platforms") or {}
    report.address = platforms.get("solana") or report.address

    _fill_basics_and_price(coin, report)
    if report.address:
        _fill_liquidity(gt, report)
        _fill_token_info(gt, report)
        _fill_security_and_holders(rpc, report)
    else:
        report.gaps.append(
            "该代币在 CoinGecko 上没有登记 Solana 合约地址，链上部分（流动性/持有人/安全标记）无法执行。"
        )
    _fill_peers(cg, coin, report)
    _derive_risk_flags(report)
    report.endpoints = _collect_endpoints(cg, gt, rpc)
    return report


def _collect_endpoints(cg, gt, rpc) -> list[str]:
    seen: list[str] = []
    for client in (cg.http, gt.http, rpc.http):
        for entry in client.request_log:
            if entry not in seen:
                seen.append(entry)
    return seen


def _resolve(cg: CoinGeckoClient, gt: GeckoTerminalClient, query: str,
             report: Report) -> dict | None:
    """Resolve ticker/name/address to a full CoinGecko coin object."""
    if _ADDRESS_RE.match(query):
        report.address = query
        try:
            return cg.coin_by_solana_contract(query)
        except Exception as exc:
            report.gaps.append(
                f"CoinGecko 按合约地址解析失败（{_short_err(exc)}），尝试用 GeckoTerminal 反查 coin id。"
            )
        try:
            token = gt.token("solana", query)
            coin_id = token.get("attributes", {}).get("coingecko_coin_id")
            if coin_id:
                return cg.coin(coin_id)
        except Exception as exc:
            report.gaps.append(f"GeckoTerminal 反查失败：{_short_err(exc)}")
        report.gaps.append("无法解析该合约地址对应的代币，尽调终止。")
        return None

    try:
        candidates = cg.search(query)
    except Exception as exc:
        report.gaps.append(f"CoinGecko 搜索失败：{_short_err(exc)}")
        return None
    if not candidates:
        report.gaps.append(f"CoinGecko 搜索不到「{query}」，尽调终止。")
        return None

    def rank_key(c):
        rank = c.get("market_cap_rank")
        return rank if isinstance(rank, int) else 999_999

    candidates.sort(key=rank_key)
    tried = 0
    for cand in candidates:
        if tried >= 3:
            break
        tried += 1
        try:
            coin = cg.coin(cand["id"])
        except Exception as exc:
            report.gaps.append(f"拉取 {cand['id']} 详情失败：{_short_err(exc)}")
            continue
        if (coin.get("platforms") or {}).get("solana"):
            if tried > 1 or cand["id"] != candidates[0]["id"]:
                report.gaps.append(
                    f"搜索词有多个候选，已选用市值排名最高且有 Solana 部署的 {coin.get('name')}（{coin.get('id')}）。"
                )
            return coin
    # Fall back to the top candidate even without a Solana deployment.
    try:
        return cg.coin(candidates[0]["id"])
    except Exception as exc:
        report.gaps.append(f"拉取候选详情失败：{_short_err(exc)}")
        return None


def _fill_basics_and_price(coin: dict, report: Report) -> None:
    src = f"{CG} GET /coins/{{id}}"
    md = coin.get("market_data") or {}

    def usd(key):
        node = md.get(key) or {}
        return node.get("usd") if isinstance(node, dict) else None

    report.basics = [
        Fact("名称", coin.get("name", "—"), src),
        Fact("符号", (coin.get("symbol") or "—").upper(), src),
        Fact("CoinGecko ID", coin.get("id", "—"), src),
        Fact("Solana 合约地址", report.address or "未登记", src),
        Fact("市值排名", f"#{coin.get('market_cap_rank')}" if coin.get("market_cap_rank") else "—", src),
        Fact("当前价格", fmt_usd(usd("current_price")), src),
        Fact("市值", fmt_usd(usd("market_cap")), src),
        Fact("完全稀释估值 (FDV)", fmt_usd(usd("fully_diluted_valuation")), src),
        Fact("流通供给", fmt_num((md.get("circulating_supply"))), src),
        Fact("总供给", fmt_num(md.get("total_supply")), src),
        Fact("最大供给", fmt_num(md.get("max_supply")) if md.get("max_supply") else "无上限/未披露", src),
        Fact("类别", "、".join(coin.get("categories") or []) or "—", src),
    ]

    def chg(key):
        node = md.get(key) or {}
        return node.get("usd") if isinstance(node, dict) else None

    ath_date = ((md.get("ath_date") or {}).get("usd") or "")[:10]
    atl_date = ((md.get("atl_date") or {}).get("usd") or "")[:10]
    report.price = [
        Fact("24h 涨跌", fmt_pct(md.get("price_change_percentage_24h")), src),
        Fact("7d 涨跌", fmt_pct(md.get("price_change_percentage_7d")), src),
        Fact("30d 涨跌", fmt_pct(md.get("price_change_percentage_30d")), src),
        Fact("24h 最高 / 最低", f"{fmt_usd(usd('high_24h'))} / {fmt_usd(usd('low_24h'))}", src),
        Fact("历史最高 (ATH)", f"{fmt_usd(usd('ath'))}（{ath_date}，距今 {fmt_pct(chg('ath_change_percentage'))}）", src),
        Fact("历史最低 (ATL)", f"{fmt_usd(usd('atl'))}（{atl_date}）", src),
        Fact("24h 总成交量（全市场）", fmt_usd(usd("total_volume")), src),
    ]


def _fill_liquidity(gt: GeckoTerminalClient, report: Report) -> None:
    addr = report.address
    src_token = f"{GT} GET /networks/solana/tokens/{{address}}"
    src_pools = f"{GT} GET /networks/solana/tokens/{{address}}/pools"
    try:
        token = gt.token("solana", addr)
        attrs = token.get("attributes", {})
        report.liquidity.append(
            Fact("链上价格（GT）", fmt_usd(attrs.get("price_usd")), src_token))
        vol = (attrs.get("volume_usd") or {}).get("h24")
        report.liquidity.append(
            Fact("链上 24h 成交量（GT）", fmt_usd(vol), src_token))
        report.liquidity.append(
            Fact("链上市值（GT）", fmt_usd(attrs.get("market_cap_usd")), src_token))
    except Exception as exc:
        report.gaps.append(f"GeckoTerminal 代币数据拉取失败：{_short_err(exc)}")

    try:
        pools = gt.token_pools("solana", addr)
    except Exception as exc:
        report.gaps.append(f"GeckoTerminal 池子数据拉取失败：{_short_err(exc)}")
        return
    pools = sorted(
        pools,
        key=lambda p: float((p.get("attributes") or {}).get("reserve_in_usd") or 0),
        reverse=True,
    )
    total_reserve = 0.0
    for pool in pools[:5]:
        a = pool.get("attributes", {})
        reserve = float(a.get("reserve_in_usd") or 0)
        total_reserve += reserve
        report.pools.append({
            "name": a.get("name", "—"),
            "dex": ((pool.get("relationships") or {}).get("dex") or {}).get("data", {}).get("id", "—"),
            "reserve": reserve,
            "volume_h24": float(((a.get("volume_usd") or {}).get("h24")) or 0),
            "created_at": (a.get("pool_created_at") or "")[:10],
        })
    if report.pools:
        top_share = report.pools[0]["reserve"] / total_reserve * 100 if total_reserve else 0
        report.liquidity.append(Fact(
            "前 5 大池储备合计", fmt_usd(total_reserve), src_pools))
        report.liquidity.append(Fact(
            "最大池占前 5 池储备比", f"{top_share:.1f}%", src_pools + "（计算）"))
    else:
        report.gaps.append("GeckoTerminal 未返回任何流动性池。")


def _fill_token_info(gt: GeckoTerminalClient, report: Report) -> None:
    """Holder distribution + authority cross-check from GT's indexed info."""
    src = f"{GT} GET /networks/solana/tokens/{{address}}/info"
    try:
        info = gt.token_info("solana", report.address)
    except Exception as exc:
        report.gaps.append(f"GeckoTerminal 代币 info 拉取失败：{_short_err(exc)}")
        return
    attrs = info.get("attributes", {})

    holders = attrs.get("holders") or {}
    dist = holders.get("distribution_percentage") or {}
    if holders.get("count") is not None:
        report.holders.append(Fact(
            "持有人数（GT 索引口径）", fmt_num(holders["count"]), src))
    if dist.get("top_10") is not None:
        top10 = float(dist["top_10"])
        report._gt_top10_share = top10  # type: ignore[attr-defined]
        report.holders.extend([
            Fact("前 10 大持有人合计占比（GT 口径）", f"{top10:.2f}%", src),
            Fact("第 11–20 大持有人合计占比", f"{float(dist.get('11_20') or 0):.2f}%", src),
            Fact("第 21–40 大持有人合计占比", f"{float(dist.get('21_40') or 0):.2f}%", src),
            Fact("其余持有人合计占比", f"{float(dist.get('rest') or 0):.2f}%", src),
            Fact("GT 持有数据更新时间", holders.get("last_updated", "—"), src),
        ])

    def yn(v):
        return {"yes": "有", "no": "无"}.get(str(v).lower(), str(v))
    if attrs.get("mint_authority") is not None:
        report.security.append(Fact(
            "铸币权限（GT 索引标记，交叉验证）", yn(attrs["mint_authority"]), src))
    if attrs.get("freeze_authority") is not None:
        report.security.append(Fact(
            "冻结权限（GT 索引标记，交叉验证）", yn(attrs["freeze_authority"]), src))
    if attrs.get("developer_holding_percentage") is not None:
        report.security.append(Fact(
            "开发者地址持仓占比", f"{float(attrs['developer_holding_percentage']):.2f}%", src))


def _fill_security_and_holders(rpc: SolanaRpcClient, report: Report) -> None:
    addr = report.address
    supply_ui = None
    decimals = None
    try:
        supply = rpc.get_token_supply(addr)
        supply_ui = supply.get("ui_amount")
        decimals = supply.get("decimals")
        report.holders.append(Fact(
            "总供给（链上）", fmt_num(supply_ui), f"{RPC} getTokenSupply"))
    except Exception as exc:
        report.gaps.append(f"Solana RPC getTokenSupply 失败：{_short_err(exc)}")

    try:
        mint = rpc.get_mint_info(addr)
        decimals = mint["decimals"]
        ma = mint["mint_authority"]
        fa = mint["freeze_authority"]
        report.security.extend([
            Fact("铸币权限 (mint authority)",
                 "仍有效：" + ma if ma else "已撤销（None）",
                 f"{RPC} getAccountInfo（解析 mint 账户）"),
            Fact("冻结权限 (freeze authority)",
                 "仍有效：" + fa if fa else "已撤销（None）",
                 f"{RPC} getAccountInfo（解析 mint 账户）"),
            Fact("小数位数", str(mint["decimals"]), f"{RPC} getAccountInfo"),
            Fact("所属程序", mint.get("owner_program") or "—", f"{RPC} getAccountInfo"),
            Fact("mint 账户数据长度",
                 f"{mint['account_data_len']} 字节" + ("（>82，可能为 Token-2022 扩展铸币）" if mint["account_data_len"] > 82 else "（标准 SPL Token 布局）"),
                 f"{RPC} getAccountInfo"),
        ])
        report._mint_authority = ma  # type: ignore[attr-defined]
        report._freeze_authority = fa  # type: ignore[attr-defined]
    except Exception as exc:
        report.gaps.append(f"Solana RPC mint 账户解析失败：{_short_err(exc)}")

    try:
        largest = rpc.get_largest_accounts(addr)
        if largest and supply_ui:
            amounts = [float(a.get("uiAmount") or 0) for a in largest]
            total_top = sum(amounts)
            def share(n):
                return sum(amounts[:n]) / supply_ui * 100 if supply_ui else 0.0
            report.holders.extend([
                Fact("最大单一账户占比", f"{share(1):.2f}%", f"{RPC} getTokenLargestAccounts（计算）"),
                Fact("前 5 大账户合计占比", f"{share(5):.2f}%", f"{RPC} getTokenLargestAccounts（计算）"),
                Fact("前 10 大账户合计占比", f"{share(10):.2f}%", f"{RPC} getTokenLargestAccounts（计算）"),
                Fact(f"前 {len(amounts)} 大账户合计占比", f"{total_top / supply_ui * 100:.2f}%", f"{RPC} getTokenLargestAccounts（计算）"),
                Fact("口径说明", "以上为最大的代币账户（交易所/池子/归属合约账户均计入），不等于独立持有人数", f"{RPC} getTokenLargestAccounts"),
            ])
            report.top_accounts = [
                {"address": a.get("address", ""), "amount": float(a.get("uiAmount") or 0),
                 "share": (float(a.get("uiAmount") or 0) / supply_ui * 100) if supply_ui else 0.0}
                for a in largest[:5]
            ]
            report._top10_share = share(10)  # type: ignore[attr-defined]
        else:
            report.gaps.append("Solana RPC 未返回最大账户列表，持有人集中度缺失。")
    except Exception as exc:
        report.gaps.append(f"Solana RPC getTokenLargestAccounts 失败：{_short_err(exc)}")


def _fill_peers(cg: CoinGeckoClient, coin: dict, report: Report) -> None:
    names = coin.get("categories") or []
    if not names:
        report.gaps.append("该代币无类别信息，同类对比跳过。")
        return
    try:
        cat_list = cg.categories_list()
    except Exception as exc:
        report.gaps.append(f"CoinGecko 类别列表拉取失败：{_short_err(exc)}")
        return
    name_to_id = {c.get("name"): c.get("category_id") for c in cat_list}
    chosen = None
    for name in names:
        if any(w in name for w in _SKIP_CATEGORY_WORDS):
            continue
        if name in name_to_id:
            chosen = (name, name_to_id[name])
            break
    if not chosen:
        report.gaps.append("未找到可用的同类类别 id，同类对比跳过。")
        return
    report.peer_category = chosen[0]
    try:
        markets = cg.category_markets(chosen[1])
    except Exception as exc:
        report.gaps.append(f"CoinGecko 同类行情拉取失败：{_short_err(exc)}")
        return

    def row(m: dict) -> dict:
        return {
            "name": m.get("name", "—"),
            "symbol": (m.get("symbol") or "—").upper(),
            "price": m.get("current_price"),
            "market_cap": m.get("market_cap"),
            "volume_24h": m.get("total_volume"),
            "chg_24h": m.get("price_change_percentage_24h"),
            "chg_7d": m.get("price_change_percentage_7d_in_currency"),
            "is_self": m.get("id") == report.coin_id,
        }

    rows = [row(m) for m in markets]
    peers = [r for r in rows if not r["is_self"]][:3]
    self_row = next((r for r in rows if r["is_self"]), None)
    if self_row is None:
        md = coin.get("market_data") or {}
        self_row = {
            "name": report.name, "symbol": report.symbol,
            "price": (md.get("current_price") or {}).get("usd"),
            "market_cap": (md.get("market_cap") or {}).get("usd"),
            "volume_24h": (md.get("total_volume") or {}).get("usd"),
            "chg_24h": md.get("price_change_percentage_24h"),
            "chg_7d": md.get("price_change_percentage_7d"),
            "is_self": True,
        }
    report.peers = sorted([self_row] + peers,
                          key=lambda r: -(r["market_cap"] or 0))


def _derive_risk_flags(report: Report) -> None:
    flags: list[str] = []
    ma = getattr(report, "_mint_authority", None)
    fa = getattr(report, "_freeze_authority", None)
    if ma:
        flags.append("⚠️ 铸币权限仍有效：发行方理论上可增发代币，存在稀释风险。")
    if fa:
        flags.append("⚠️ 冻结权限仍有效：发行方理论上可冻结持币账户。")
    if ma is None and fa is None and report.security:
        flags.append("✅ 铸币与冻结权限均已撤销：合约层面的中心化权限风险较低。")
    top10 = getattr(report, "_top10_share", None)
    basis = "前 10 大账户合计占供给"
    if top10 is None:
        top10 = getattr(report, "_gt_top10_share", None)
        basis = "前 10 大持有人合计占比（GT 口径）"
    if top10 is not None:
        if top10 >= 60:
            flags.append(f"⚠️ 持有人集中度高：{basis} {top10:.1f}%，大额抛售冲击风险大。")
        elif top10 >= 40:
            flags.append(f"⚠️ 持有人集中度中等偏高：{basis} {top10:.1f}%，需留意大户动向。")
    report.risk_flags = flags
