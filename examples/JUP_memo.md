# 代币尽调备忘：Jupiter (JUP)

- 查询输入：`JUP`
- CoinGecko ID：`jupiter-exchange-solana`
- Solana 合约地址：`JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN`
- 生成时间：2026-12-04 03:05 UTC
- CoinGecko 通道：pro-api (key from .env)
- 数据来源：CoinGecko API、GeckoTerminal API、Solana JSON-RPC（逐项标注于各表）

> 本备忘由自动化尽调 agent 生成，所有数字均标注来源端点；「初步风险标记」为规则启发式提示，不构成投资建议。

## 1. 基本信息

| 项目 | 数值 | 来源 |
|---|---|---|
| 名称 | Jupiter | CoinGecko GET /coins/{id} |
| 符号 | JUP | CoinGecko GET /coins/{id} |
| CoinGecko ID | jupiter-exchange-solana | CoinGecko GET /coins/{id} |
| Solana 合约地址 | JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN | CoinGecko GET /coins/{id} |
| 市值排名 | #76 | CoinGecko GET /coins/{id} |
| 当前价格 | $0.233821 | CoinGecko GET /coins/{id} |
| 市值 | $775,233,831.00 | CoinGecko GET /coins/{id} |
| 完全稀释估值 (FDV) | $1,602,489,917.00 | CoinGecko GET /coins/{id} |
| 流通供给 | 3,319,369,204 | CoinGecko GET /coins/{id} |
| 总供给 | 6,861,485,487 | CoinGecko GET /coins/{id} |
| 最大供给 | 10,000,000,000 | CoinGecko GET /coins/{id} |
| 类别 | Decentralized Exchange (DEX)、Exchange-based Tokens、Decentralized Finance (DeFi)、Perpetuals、Solana Ecosystem、Launchpad、GMCI DeFi Index、Dex Aggregator、GMCI Index、Made in USA、Unichain Ecosystem | CoinGecko GET /coins/{id} |

## 2. 价格表现

| 项目 | 数值 | 来源 |
|---|---|---|
| 24h 涨跌 | +1.04% | CoinGecko GET /coins/{id} |
| 7d 涨跌 | -4.46% | CoinGecko GET /coins/{id} |
| 30d 涨跌 | -2.94% | CoinGecko GET /coins/{id} |
| 24h 最高 / 最低 | $0.242514 / $0.207342 | CoinGecko GET /coins/{id} |
| 历史最高 (ATH) | $2.00（2024-01-31，距今 -88.31%） | CoinGecko GET /coins/{id} |
| 历史最低 (ATL) | $0.135801（2026-02-12） | CoinGecko GET /coins/{id} |
| 24h 总成交量（全市场） | $71,048,434.00 | CoinGecko GET /coins/{id} |

## 3. 流动性（Solana 链上）

| 项目 | 数值 | 来源 |
|---|---|---|
| 链上价格（GT） | $0.235612 | GeckoTerminal GET /networks/solana/tokens/{address} |
| 链上 24h 成交量（GT） | $8,134,214.96 | GeckoTerminal GET /networks/solana/tokens/{address} |
| 链上市值（GT） | $782,083,799.09 | GeckoTerminal GET /networks/solana/tokens/{address} |
| 前 5 大池储备合计 | $2,797,176.75 | GeckoTerminal GET /networks/solana/tokens/{address}/pools |
| 最大池占前 5 池储备比 | 57.3% | GeckoTerminal GET /networks/solana/tokens/{address}/pools（计算） |

**主要流动性池（按储备排序，前 5）**

| 池子 | DEX | 储备 (USD) | 24h 成交量 (USD) | 创建日期 | 来源 |
|---|---|---|---|---|---|
| JUP / SOL | meteora | $1,602,203.24 | $2,591,874.71 | 2024-03-19 | GeckoTerminal GET /networks/solana/tokens/{address}/pools |
| JUP / SOL | orca | $468,872.14 | $2,312,016.46 | 2026-05-01 | GeckoTerminal GET /networks/solana/tokens/{address}/pools |
| JUP / JitoSOL | meteora | $346,492.01 | $165,203.88 | 2024-03-19 | GeckoTerminal GET /networks/solana/tokens/{address}/pools |
| JUP / USDC | meteora | $197,731.70 | $518,945.56 | 2024-05-27 | GeckoTerminal GET /networks/solana/tokens/{address}/pools |
| JUP / bSOL | meteora | $181,877.65 | $44,739.78 | 2024-03-19 | GeckoTerminal GET /networks/solana/tokens/{address}/pools |

## 4. 持有人集中度

| 项目 | 数值 | 来源 |
|---|---|---|
| 持有人数（GT 索引口径） | 825,252 | GeckoTerminal GET /networks/solana/tokens/{address}/info |
| 前 10 大持有人合计占比（GT 口径） | 64.65% | GeckoTerminal GET /networks/solana/tokens/{address}/info |
| 第 11–20 大持有人合计占比 | 6.44% | GeckoTerminal GET /networks/solana/tokens/{address}/info |
| 第 21–40 大持有人合计占比 | 5.66% | GeckoTerminal GET /networks/solana/tokens/{address}/info |
| 其余持有人合计占比 | 23.26% | GeckoTerminal GET /networks/solana/tokens/{address}/info |
| GT 持有数据更新时间 | 2026-12-04T03:03:38Z | GeckoTerminal GET /networks/solana/tokens/{address}/info |
| 总供给（链上） | 6,861,485,400 | Solana RPC getTokenSupply |

## 5. 安全标记（合约权限）

| 项目 | 数值 | 来源 |
|---|---|---|
| 铸币权限（GT 索引标记，交叉验证） | 无 | GeckoTerminal GET /networks/solana/tokens/{address}/info |
| 冻结权限（GT 索引标记，交叉验证） | 无 | GeckoTerminal GET /networks/solana/tokens/{address}/info |
| 开发者地址持仓占比 | 0.00% | GeckoTerminal GET /networks/solana/tokens/{address}/info |
| 铸币权限 (mint authority) | 已撤销（None） | Solana RPC getAccountInfo（解析 mint 账户） |
| 冻结权限 (freeze authority) | 已撤销（None） | Solana RPC getAccountInfo（解析 mint 账户） |
| 小数位数 | 6 | Solana RPC getAccountInfo |
| 所属程序 | TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA | Solana RPC getAccountInfo |
| mint 账户数据长度 | 82 字节（标准 SPL Token 布局） | Solana RPC getAccountInfo |

## 6. 同类对比

类别：**Decentralized Exchange (DEX)**（按市值排序，本币以 ★ 标示）

| 代币 | 价格 | 市值 | 24h 成交量 | 24h 涨跌 | 7d 涨跌 | 来源 |
|---|---|---|---|---|---|---|
| Hyperliquid (HYPE) | $63.96 | $15,196,615,157.00 | $2,593,674,949.00 | +0.47% | +1.95% | CoinGecko GET /coins/markets?category=... |
| Uniswap (UNI) | $4.46 | $2,709,025,692.00 | $734,223,613.00 | -6.67% | -4.71% | CoinGecko GET /coins/markets?category=... |
| Aster (ASTER) | $0.392538 | $1,010,435,172.00 | $289,746,968.00 | -17.02% | -22.27% | CoinGecko GET /coins/markets?category=... |
| Jupiter (JUP) ★ | $0.234691 | $779,026,487.00 | $71,731,274.00 | +1.43% | -2.51% | CoinGecko GET /coins/markets?category=... |

## 7. 初步风险标记（规则启发式）

- ✅ 铸币与冻结权限均已撤销：合约层面的中心化权限风险较低。
- ⚠️ 持有人集中度高：前 10 大持有人合计占比（GT 口径） 64.6%，大额抛售冲击风险大。

## 8. 数据缺口与说明

- Solana RPC getTokenLargestAccounts 失败：HTTP 429 for POST https://api.mainnet-beta.solana.com (getTokenLargestAccounts)

## 附：本次实际调用的端点

- `GET https://pro-api.coingecko.com/api/v3/search`
- `GET https://pro-api.coingecko.com/api/v3/coins/jupiter-exchange-solana`
- `GET https://pro-api.coingecko.com/api/v3/coins/categories/list`
- `GET https://pro-api.coingecko.com/api/v3/coins/markets`
- `GET https://api.geckoterminal.com/api/v2/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN`
- `GET https://api.geckoterminal.com/api/v2/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN/pools`
- `GET https://api.geckoterminal.com/api/v2/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN/info`
- `POST https://api.mainnet-beta.solana.com (getTokenSupply)`
- `POST https://api.mainnet-beta.solana.com (getAccountInfo)`

---
数据来源：CoinGecko (https://www.coingecko.com)、GeckoTerminal (https://www.geckoterminal.com)、Solana JSON-RPC。