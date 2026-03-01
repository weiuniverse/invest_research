"""
Stock Research: Management & Insider Transaction Fetcher
Usage: python fetch_management.py <TICKER>

Fetches:
  - Insider roster (officers & directors with holdings)
  - Insider transaction history (Form 4)
  - Summary of buying vs selling behavior
"""
import yfinance as yf
import pandas as pd
import sys
from collections import defaultdict

def fetch_management(ticker_sym: str):
    t = yf.Ticker(ticker_sym)

    print(f"\n{'='*70}")
    print(f"  MANAGEMENT & INSIDER ANALYSIS — {ticker_sym}")
    print(f"{'='*70}")

    # ── Insider Roster ──────────────────────────────────────────────────────
    print("\n── INSIDER ROSTER (Current Holdings) ──")
    try:
        roster = t.insider_roster_holders
        if roster is not None and not roster.empty:
            print(roster.to_string())
    except Exception as e:
        print(f"  Error: {e}")

    # ── 6-Month Buy/Sell Summary ────────────────────────────────────────────
    print("\n── INSIDER PURCHASES SUMMARY (Last 6 Months) ──")
    try:
        purch = t.insider_purchases
        if purch is not None and not purch.empty:
            print(purch.to_string())
    except Exception as e:
        print(f"  Error: {e}")

    # ── Full Transaction History ────────────────────────────────────────────
    print("\n── INSIDER TRANSACTIONS (Form 4 — Recent 80) ──")
    code_map = {
        'S': 'SELL ⬇️', 'P': 'BUY ⬆️', 'A': 'AWARD',
        'F': 'TAX_WITHHOLD', 'M': 'EXERCISE', 'G': 'GIFT',
        'D': 'DISPOSE', 'J': 'OTHER', 'V': 'VOLUNTARY',
    }
    try:
        ins = t.insider_transactions
        if ins is None or ins.empty:
            print("  No data available.")
        else:
            # Print formatted table
            print(f"\n  {'Date':>12}  {'Insider':<30}  {'Position':<28}  {'Type':<14}  {'Shares':>10}  {'Value':>14}")
            print("  " + "-"*110)
            for _, row in ins.head(80).iterrows():
                txn_type = row.get('Text', '')
                code = ''
                if 'Sale' in txn_type:      code = 'SELL ⬇️'
                elif 'Purchase' in txn_type: code = 'BUY ⬆️'
                elif 'Award' in txn_type:    code = 'AWARD'
                elif 'Gift' in txn_type:     code = 'GIFT'
                elif 'Exercise' in txn_type: code = 'EXERCISE'
                elif 'Conversion' in txn_type: code = 'CONVERT'
                else: code = txn_type[:14]

                shares = row.get('Shares', 0)
                value  = row.get('Value', 0)
                insider = str(row.get('Insider', ''))[:30]
                position = str(row.get('Position', ''))[:28]
                date = str(row.get('Start Date', ''))[:12]
                val_str = f"${value:>12,.0f}" if value and value > 0 else "         N/A"
                sh_str  = f"{shares:>10,.0f}" if shares else "         N/A"
                print(f"  {date:>12}  {insider:<30}  {position:<28}  {code:<14}  {sh_str}  {val_str}")

            # ── Per-Person Summary ──────────────────────────────────────────
            print(f"\n── PER-PERSON SELL SUMMARY ──")
            person_sells = defaultdict(lambda: {'shares': 0, 'value': 0, 'txns': 0})
            person_buys  = defaultdict(lambda: {'shares': 0, 'value': 0, 'txns': 0})
            for _, row in ins.iterrows():
                txn_type = str(row.get('Text', ''))
                insider  = str(row.get('Insider', ''))
                shares   = float(row.get('Shares', 0) or 0)
                value    = float(row.get('Value',  0) or 0)
                if 'Sale' in txn_type:
                    person_sells[insider]['shares'] += shares
                    person_sells[insider]['value']  += value
                    person_sells[insider]['txns']   += 1
                elif 'Purchase' in txn_type:
                    person_buys[insider]['shares']  += shares
                    person_buys[insider]['value']   += value
                    person_buys[insider]['txns']    += 1

            if person_sells:
                # Sort by value descending
                sorted_sellers = sorted(person_sells.items(), key=lambda x: x[1]['value'], reverse=True)
                print(f"\n  {'Insider':<35}  {'Total Sold':>12}  {'Total Value':>14}  {'#Txns':>6}")
                print("  " + "-"*72)
                for name, d in sorted_sellers:
                    print(f"  {name:<35}  {d['shares']:>12,.0f}  ${d['value']:>12,.0f}  {d['txns']:>6}")

    except Exception as e:
        print(f"  Error: {e}")
        import traceback; traceback.print_exc()

    print()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python fetch_management.py <TICKER>")
        sys.exit(1)
    fetch_management(sys.argv[1].upper())
