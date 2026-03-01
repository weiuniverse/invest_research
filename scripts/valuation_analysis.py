"""
Stock Research: Valuation Analysis
Usage: python valuation_analysis.py <TICKER>

Runs:
  - EV/Revenue implied price at different multiples
  - 3-year DCF scenario analysis (Bull / Base / Bear)
  - Quarterly revenue & margin trend
"""
import yfinance as yf
import numpy as np
import sys

def run_valuation(ticker_sym: str):
    t    = yf.Ticker(ticker_sym)
    info = t.info

    price         = info.get('currentPrice', 0)
    shares        = info.get('sharesOutstanding', 0)
    mktcap        = price * shares
    total_debt    = info.get('totalDebt', 0)
    total_cash    = info.get('totalCash', 0)
    net_debt      = total_debt - total_cash
    ev            = mktcap + net_debt
    rev_ltm       = info.get('totalRevenue', 0)
    gm_ltm        = info.get('grossMargins', 0)
    rev_growth    = info.get('revenueGrowth', 0)

    print(f"\n{'='*70}")
    print(f"  VALUATION ANALYSIS — {ticker_sym}")
    print(f"{'='*70}")

    print(f"\n── Current Snapshot ──")
    print(f"  Price:          ${price:.2f}")
    print(f"  Market Cap:     ${mktcap/1e9:.2f}B")
    print(f"  Net Debt:       ${net_debt/1e9:.2f}B")
    print(f"  EV:             ${ev/1e9:.2f}B")
    print(f"  LTM Revenue:    ${rev_ltm/1e9:.2f}B")
    print(f"  LTM Gross Margin: {gm_ltm*100:.1f}%")
    print(f"  EV/LTM Revenue: {ev/rev_ltm:.2f}x" if rev_ltm else "  EV/Revenue: N/A")
    print(f"  LTM Rev Growth: {rev_growth*100:.1f}%")

    # ── NTM Revenue estimate (analyst consensus) ─────────────────────────
    ntm_rev = rev_ltm * (1 + rev_growth) if rev_ltm and rev_growth else None
    try:
        rev_est = t.revenue_estimate
        if rev_est is not None and '0y' in rev_est.index:
            ntm_rev = float(rev_est.loc['0y', 'avg'])
    except Exception:
        pass

    if ntm_rev:
        print(f"\n── Implied Price at EV/NTM Revenue Multiples ──")
        print(f"  NTM Revenue Estimate: ${ntm_rev/1e9:.2f}B")
        print(f"\n  {'Multiple':>8}  {'Implied EV':>12}  {'Implied Price':>14}  {'vs Current':>10}")
        for mult in [4, 5, 6, 7, 8, 10, 12, 15]:
            impl_ev    = mult * ntm_rev
            impl_price = (impl_ev - net_debt) / shares if shares else 0
            delta      = (impl_price / price - 1) * 100 if price else 0
            marker = " ←" if abs(ev / ntm_rev - mult) < 0.5 else ""
            print(f"  {mult:>7}x  ${impl_ev/1e9:>9.2f}B    ${impl_price:>10.2f}    {delta:>+8.1f}%{marker}")

    # ── 3-Year Scenario Analysis ─────────────────────────────────────────
    print(f"\n── 3-Year Price Target Scenarios ──")
    print(f"  (Terminal EV/Revenue approach, 3-year horizon)\n")
    scenarios = {
        "Bull 🐂": dict(cagr=0.28, ev_rev=10, discount=0.10),
        "Base 📊": dict(cagr=0.22, ev_rev=7,  discount=0.12),
        "Bear 🐻": dict(cagr=0.12, ev_rev=4,  discount=0.14),
    }
    base_rev = ntm_rev or rev_ltm
    print(f"  {'Scenario':>10}  {'3yr Rev':>10}  {'EV Mult':>8}  {'2028 EV':>10}  {'Target':>8}  {'Upside':>8}")
    for name, s in scenarios.items():
        rev_3yr    = base_rev * (1 + s['cagr'])**3
        ev_3yr     = rev_3yr * s['ev_rev']
        pv_ev      = ev_3yr / (1 + s['discount'])**3
        tgt_price  = (pv_ev - net_debt) / shares if shares else 0
        upside     = (tgt_price / price - 1) * 100 if price else 0
        print(f"  {name:>10}  ${rev_3yr/1e9:>7.2f}B    {s['ev_rev']:>5.0f}x  ${ev_3yr/1e9:>7.2f}B  ${tgt_price:>6.2f}  {upside:>+6.1f}%")

    # ── Quarterly Trend ──────────────────────────────────────────────────
    print(f"\n── Quarterly Revenue & Gross Profit Trend ──")
    try:
        qfin = t.quarterly_financials
        qcf  = t.quarterly_cashflow
        cols = qfin.columns[:8]   # most recent 8 quarters
        print(f"\n  {'Quarter':>12}  {'Revenue':>10}  {'GrossProfit':>12}  {'GM%':>6}  {'OpCF':>10}")
        for col in cols:
            rev_q = qfin.loc['Total Revenue', col] if 'Total Revenue' in qfin.index else None
            gp_q  = qfin.loc['Gross Profit', col]  if 'Gross Profit'  in qfin.index else None
            ocf_q = None
            try:
                ocf_q = qcf.loc['Operating Cash Flow', col]
            except Exception:
                pass
            if rev_q and gp_q:
                gm_q = gp_q / rev_q * 100
                ocf_str = f"${ocf_q/1e6:>+7.1f}M" if ocf_q is not None else "     N/A"
                print(f"  {str(col.date()):>12}  ${rev_q/1e6:>7.1f}M    ${gp_q/1e6:>8.1f}M  {gm_q:>5.1f}%  {ocf_str}")
    except Exception as e:
        print(f"  Could not compute quarterly trend: {e}")

    print()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python valuation_analysis.py <TICKER>")
        sys.exit(1)
    run_valuation(sys.argv[1].upper())
