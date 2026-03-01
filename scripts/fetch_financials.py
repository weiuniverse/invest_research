"""
Stock Research: Financial Data Fetcher
Usage: python fetch_financials.py <TICKER> <OUTPUT_DIR>

Fetches comprehensive financial data from Yahoo Finance via yfinance.
Saves price history CSV and prints all key metrics.
"""
import yfinance as yf
import pandas as pd
import sys
import os

def fetch_all(ticker_sym: str, output_dir: str):
    ticker = yf.Ticker(ticker_sym)
    info = ticker.info

    print(f"\n{'='*70}")
    print(f"  {ticker_sym} ({info.get('longName', 'N/A')}) — Financial Data")
    print(f"{'='*70}")

    # ── Basic Info ──────────────────────────────────────────────────────────
    print("\n── BASIC INFO ──")
    fields = [
        'longName', 'sector', 'industry', 'fullTimeEmployees', 'website',
        'currentPrice', 'marketCap', 'enterpriseValue',
        'trailingPE', 'forwardPE', 'priceToSalesTrailing12Months',
        'priceToBook', 'enterpriseToRevenue', 'enterpriseToEbitda',
        'revenueGrowth', 'grossMargins', 'operatingMargins', 'profitMargins',
        'totalRevenue', 'grossProfits', 'ebitda',
        'totalDebt', 'totalCash', 'freeCashflow', 'operatingCashflow',
        'shortRatio', 'floatShares', 'sharesOutstanding',
        'heldPercentInsiders', 'heldPercentInstitutions',
        '52WeekHigh', '52WeekLow', 'beta',
    ]
    for f in fields:
        v = info.get(f, 'N/A')
        print(f"  {f}: {v}")

    print("\n── BUSINESS SUMMARY ──")
    print(info.get('longBusinessSummary', 'N/A'))

    # ── Income Statement ────────────────────────────────────────────────────
    print("\n── INCOME STATEMENT (Annual) ──")
    print(ticker.financials.to_string())

    print("\n── INCOME STATEMENT (Quarterly) ──")
    print(ticker.quarterly_financials.to_string())

    # ── Balance Sheet ───────────────────────────────────────────────────────
    print("\n── BALANCE SHEET (Annual) ──")
    print(ticker.balance_sheet.to_string())

    # ── Cash Flow ───────────────────────────────────────────────────────────
    print("\n── CASH FLOW (Annual) ──")
    print(ticker.cashflow.to_string())

    print("\n── CASH FLOW (Quarterly) ──")
    print(ticker.quarterly_cashflow.to_string())

    # ── Analyst Estimates ───────────────────────────────────────────────────
    print("\n── ANALYST RECOMMENDATIONS (Recent) ──")
    try:
        recs = ticker.recommendations
        if recs is not None:
            print(recs.tail(5).to_string())
    except Exception:
        print("N/A")

    print("\n── EARNINGS ESTIMATES ──")
    try:
        print(ticker.earnings_estimate.to_string())
    except Exception:
        print("N/A")

    print("\n── REVENUE ESTIMATES ──")
    try:
        print(ticker.revenue_estimate.to_string())
    except Exception:
        print("N/A")

    # ── Holders ─────────────────────────────────────────────────────────────
    print("\n── TOP INSTITUTIONAL HOLDERS ──")
    try:
        inst = ticker.institutional_holders
        if inst is not None:
            print(inst.to_string())
    except Exception:
        print("N/A")

    print("\n── MAJOR HOLDERS ──")
    try:
        mh = ticker.major_holders
        if mh is not None:
            print(mh.to_string())
    except Exception:
        print("N/A")

    # ── Insider Transactions ─────────────────────────────────────────────────
    print("\n── INSIDER TRANSACTIONS (Form 4, Recent 60) ──")
    try:
        ins = ticker.insider_transactions
        if ins is not None:
            print(ins.head(60).to_string())
    except Exception:
        print("N/A")

    print("\n── INSIDER ROSTER ──")
    try:
        roster = ticker.insider_roster_holders
        if roster is not None:
            print(roster.to_string())
    except Exception:
        print("N/A")

    print("\n── INSIDER PURCHASES (6m summary) ──")
    try:
        purch = ticker.insider_purchases
        if purch is not None:
            print(purch.to_string())
    except Exception:
        print("N/A")

    # ── Price History ────────────────────────────────────────────────────────
    print("\n── PRICE HISTORY (1 Year) ──")
    hist = ticker.history(period="1y")
    high_52 = hist['High'].max()
    low_52  = hist['Low'].min()
    cur     = hist['Close'].iloc[-1]
    ytd_ret = (cur / hist['Close'].iloc[0] - 1) * 100
    print(f"  52-Week High : ${high_52:.2f}")
    print(f"  52-Week Low  : ${low_52:.2f}")
    print(f"  Current      : ${cur:.2f}")
    print(f"  YTD Return   : {ytd_ret:+.1f}%")

    os.makedirs(output_dir, exist_ok=True)
    csv_path = os.path.join(output_dir, "price_history.csv")
    hist.to_csv(csv_path)
    print(f"  Saved → {csv_path}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python fetch_financials.py <TICKER> <OUTPUT_DIR>")
        sys.exit(1)
    fetch_all(sys.argv[1].upper(), sys.argv[2])
