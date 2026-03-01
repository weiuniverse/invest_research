"""
Stock Research: Competitor Comparison
Usage: python fetch_competitors.py <TICKER> [COMP1 COMP2 ...]

Fetches key metrics for target company and its competitors.
"""
import yfinance as yf
import pandas as pd
import sys

def fetch_comps(target: str, competitors: list):
    tickers = [target] + competitors
    rows = []
    for sym in tickers:
        try:
            info = yf.Ticker(sym).info
            rows.append({
                'Ticker':      sym,
                'Company':     info.get('longName', sym)[:30],
                'MktCap($B)':  round(info.get('marketCap', 0) / 1e9, 2),
                'Rev($M)':     round(info.get('totalRevenue', 0) / 1e6, 0),
                'RevGrowth%':  f"{info.get('revenueGrowth', 0)*100:.1f}%",
                'GrossMargin%':f"{info.get('grossMargins', 0)*100:.1f}%",
                'OpMargin%':   f"{info.get('operatingMargins', 0)*100:.1f}%",
                'NetMargin%':  f"{info.get('profitMargins', 0)*100:.1f}%",
                'P/S':         round(info.get('priceToSalesTrailing12Months', 0), 2),
                'EV/Rev':      round(info.get('enterpriseToRevenue', 0), 2),
                'EV/EBITDA':   round(info.get('enterpriseToEbitda', 0), 2),
            })
        except Exception as e:
            print(f"  Warning: could not fetch {sym}: {e}")

    df = pd.DataFrame(rows)
    print(f"\n{'='*70}")
    print(f"  Comparable Company Analysis — Target: {target}")
    print(f"{'='*70}\n")
    print(df.to_string(index=False))
    return df


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python fetch_competitors.py <TICKER> [COMP1 COMP2 ...]")
        sys.exit(1)
    target = sys.argv[1].upper()
    comps  = [c.upper() for c in sys.argv[2:]]
    fetch_comps(target, comps)
