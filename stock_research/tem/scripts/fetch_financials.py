"""
TEM (Tempus AI) Financial Data Fetcher
Fetches and saves key financial metrics for analysis
"""
import yfinance as yf
import pandas as pd
import json
from datetime import datetime

ticker = yf.Ticker("TEM")

# ── Basic Info ──
info = ticker.info
print("=== BASIC INFO ===")
for k in ['longName','sector','industry','fullTimeEmployees','website',
          'longBusinessSummary','currentPrice','marketCap','enterpriseValue',
          'trailingPE','forwardPE','priceToSalesTrailing12Months','priceToBook',
          'enterpriseToRevenue','enterpriseToEbitda',
          'revenueGrowth','grossMargins','operatingMargins','profitMargins',
          'totalRevenue','grossProfits','ebitda','totalDebt','totalCash',
          'freeCashflow','operatingCashflow','beta','52WeekHigh','52WeekLow',
          'shortRatio','floatShares','sharesOutstanding','heldPercentInsiders','heldPercentInstitutions']:
    print(f"  {k}: {info.get(k, 'N/A')}")

# ── Income Statement ──
print("\n=== INCOME STATEMENT (Annual) ===")
income = ticker.financials
print(income.to_string())

print("\n=== INCOME STATEMENT (Quarterly) ===")
income_q = ticker.quarterly_financials
print(income_q.to_string())

# ── Balance Sheet ──
print("\n=== BALANCE SHEET (Annual) ===")
balance = ticker.balance_sheet
print(balance.to_string())

# ── Cash Flow ──
print("\n=== CASH FLOW (Annual) ===")
cashflow = ticker.cashflow
print(cashflow.to_string())

print("\n=== CASH FLOW (Quarterly) ===")
cashflow_q = ticker.quarterly_cashflow
print(cashflow_q.to_string())

# ── Analyst Estimates ──
print("\n=== ANALYST RECOMMENDATIONS ===")
try:
    recs = ticker.recommendations
    if recs is not None:
        print(recs.tail(20).to_string())
except:
    print("N/A")

print("\n=== EARNINGS ESTIMATES ===")
try:
    print(ticker.earnings_estimate.to_string())
except:
    print("N/A")

print("\n=== REVENUE ESTIMATES ===")
try:
    print(ticker.revenue_estimate.to_string())
except:
    print("N/A")

# ── Institutional Holders ──
print("\n=== TOP INSTITUTIONAL HOLDERS ===")
try:
    inst = ticker.institutional_holders
    if inst is not None:
        print(inst.to_string())
except:
    print("N/A")

print("\n=== MAJOR HOLDERS ===")
try:
    mh = ticker.major_holders
    if mh is not None:
        print(mh.to_string())
except:
    print("N/A")

# ── Price History ──
print("\n=== PRICE HISTORY (1 year) ===")
hist = ticker.history(period="1y")
print(f"IPO/52wk High: {hist['High'].max():.2f}")
print(f"52wk Low: {hist['Low'].min():.2f}")
print(f"Current: {hist['Close'].iloc[-1]:.2f}")
print(f"YTD Return: {((hist['Close'].iloc[-1]/hist['Close'].iloc[0])-1)*100:.1f}%")

# Save price history
hist.to_csv("/mnt/d/document/invest_research/stock_research/tem/price_history.csv")
print("\nPrice history saved to price_history.csv")

