# 美股价值投资研究工作区

个人价值投资研究库，针对美国上市公司进行系统性基本面分析，生成结构化中文研究报告。

## 已覆盖标的

| 股票代码 | 公司 |
|----------|------|
| AAPL | 苹果 |
| AMZN | 亚马逊 |
| GOOGL | Alphabet（谷歌） |
| META | Meta（Facebook） |
| MSFT | 微软 |
| NVDA | 英伟达 |
| TEM | Tempus AI |
| TSLA | 特斯拉 |

## 目录结构

```
invest_research/
├── scripts/                      # 共用数据抓取脚本
│   ├── fetch_financials.py       # 利润表、资产负债表、现金流、持股人、内部人交易
│   ├── fetch_competitors.py      # 可比公司对照表
│   ├── fetch_management.py       # Form 4 内部人交易 + 各人卖出汇总
│   ├── valuation_analysis.py     # EV/Rev 隐含价格表 + 三情景 DCF
│   └── price_trend_risk.py       # MA/RSI/MACD、相对 SPY α、做空数据、风险标志
├── stock_research/
│   └── {ticker}/                 # 每只股票一个目录（小写）
│       ├── research.md           # 主报告（12章，中文）
│       ├── management_analysis.md # 管理层深度分析（可选）
│       └── data/                 # 原始数据（price_history.csv 等）
└── archived/                     # 已完成或过期的研究
```

## 数据脚本用法

所有脚本依赖 `yfinance`，结果输出到标准输出。

```bash
# 财务数据（同时保存 price_history.csv）
python scripts/fetch_financials.py <TICKER> stock_research/<ticker>/

# 可比公司
python scripts/fetch_competitors.py <TICKER> [COMP1 COMP2 ...]

# 内部人交易与管理层名单
python scripts/fetch_management.py <TICKER>

# 估值倍数 + 三年情景分析
python scripts/valuation_analysis.py <TICKER>

# 技术趋势（MA/RSI/MACD）+ 风险预警
python scripts/price_trend_risk.py <TICKER>
```

> **依赖注意**：`sec-edgar-api 1.1.0` 要求 `pyrate-limiter` **3.x**（不兼容 4.x）。
> ```bash
> pip install "pyrate-limiter<4.0"
> ```

## 研究报告结构（12章）

每份 `research.md` 遵循固定章节：

1. **公司概况** — 主营业务与市场定位
2. **业务模式与产品矩阵** — 收入来源与产品线
3. **财务深度分析** — 营收、利润率、自由现金流、资产负债表
4. **估值分析** — 倍数法、可比公司、三情景目标价
5. **竞争格局分析** — 市场份额与竞争对手
6. **知名投资者与机构持股** — 机构与知名投资者持仓
7. **管理层分析** — 高管背景与内部人交易信号
8. **护城河分析** — 巴菲特 / 芒格 / 段永平框架
9. **主要风险因素** — 宏观、行业与公司层面风险
10. **近期走势分析** — 技术面（MA/RSI/MACD 输出）
11. **近期风险提示** — 风险预警（`price_trend_risk.py` 输出）
12. **投资结论** — 综合评分表与买入/持有/回避建议

`management_analysis.md` 补充高管、董事会及内部人交易模式的六节深度分析。

## 研究流程

使用 `/stock-research <TICKER> [可比公司...]` 指令自动执行完整研究流水线：

1. 创建 `stock_research/<ticker>/` 目录
2. 并行运行全部五个数据脚本
3. 网络检索管理层背景、最新事件、分析师目标价
4. 生成 `research.md` 与 `management_analysis.md`

所有报告以**中文**撰写，数据来源（yfinance/SEC）及日期明确标注。负面信号（内部人大量卖出、持续烧钱）如实呈现，不作粉饰。
