# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Purpose

This is a personal value-investing research workspace. It contains Python data-fetching scripts and Markdown research reports for publicly traded US stocks.

## Directory Structure

```
invest_research/
├── scripts/                    # Shared data-fetching scripts (run from any stock task)
│   ├── fetch_financials.py     # Income statement, balance sheet, cash flow, holders, insider txns
│   ├── fetch_competitors.py    # Comparable company table
│   ├── fetch_management.py     # Form 4 insider transactions + per-person sell summary
│   ├── valuation_analysis.py   # EV/Rev implied price table + 3-scenario DCF
│   └── price_trend_risk.py     # MA/RSI/MACD, SPY alpha, short interest, risk flags
├── stock_research/
│   └── {ticker}/               # One directory per stock (lowercase)
│       ├── research.md         # Main 12-chapter report (Chinese)
│       ├── management_analysis.md  # Optional management deep-dive
│       └── price_history.csv   # Saved by fetch_financials.py
└── archived/                   # Completed/stale research
```

## Running the Scripts

All scripts use `yfinance` and print to stdout. Run from any directory.

```bash
# Financial data + saves price_history.csv to output dir
python scripts/fetch_financials.py <TICKER> stock_research/<ticker>/

# Comparable companies
python scripts/fetch_competitors.py <TICKER> [COMP1 COMP2 ...]

# Insider transactions and management roster
python scripts/fetch_management.py <TICKER>

# Valuation multiples + 3-year scenario analysis
python scripts/valuation_analysis.py <TICKER>

# Technical trend (MA/RSI/MACD) + risk alerts
python scripts/price_trend_risk.py <TICKER>
```

For a full research workflow, run tasks A–D in parallel (see the `stock-research` skill).

## Key Dependency Constraint

`sec-edgar-api 1.1.0` requires `pyrate-limiter` **3.x** (not 4.x). If reinstalling:
```bash
pip install "pyrate-limiter<4.0"
```

## Research Report Structure

Each `research.md` follows a fixed 12-chapter structure (in Chinese):

1. 公司概况 — Company overview
2. 业务模式与产品矩阵 — Business model
3. 财务深度分析 — Financial analysis (revenue, margins, FCF, balance sheet)
4. 估值分析 — Valuation (multiples, comps, 3-scenario targets)
5. 竞争格局分析 — Competitive landscape
6. 知名投资者与机构持股 — Institutional & notable shareholders
7. 管理层分析 — Management (with insider-trading signals)
8. 护城河分析 — Moat analysis (Buffett / Munger / Duan Yongping frameworks)
9. 主要风险因素 — Risk factors
10. 近期走势分析 — Technical trend (output from `price_trend_risk.py`)
11. 近期风险提示 — Risk alerts (output from `price_trend_risk.py`)
12. 投资结论 — Investment conclusion with scoring table

`management_analysis.md` adds a 6-section deep-dive on executives, board, and insider-trade patterns.

## Workflow: /stock-research Skill

The `/stock-research <TICKER> [comps...]` skill automates the full pipeline:

1. Creates `stock_research/<ticker>/`
2. Runs all five scripts (A–D in parallel, then valuation)
3. Searches the web for management backgrounds, latest events, analyst targets
4. Writes `research.md` and `management_analysis.md`

All reports are written in **Chinese**. Financial data is labeled with its source (yfinance/SEC) and date. Negative signals (insider selling, cash burn) must be reported honestly—never softened.
