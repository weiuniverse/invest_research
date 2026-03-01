"""
TEM (Tempus AI) Valuation Analysis
- Comparable company analysis (EV/Revenue, P/S multiples)
- DCF sensitivity analysis
- Bull/Base/Bear scenarios
"""
import pandas as pd
import numpy as np

print("=" * 70)
print("TEMPUS AI (TEM) VALUATION ANALYSIS")
print(f"Analysis Date: 2026-03-01")
print("=" * 70)

# ── Current Metrics ──────────────────────────────────────────────
share_price   = 53.25
shares_out    = 173.73e6   # shares outstanding
mktcap        = share_price * shares_out      # ~$9.25B
net_debt      = 634e6                         # total debt - cash
ev            = mktcap + net_debt             # ~$9.88B
rev_ltm       = 1271.8e6                      # LTM revenue (2025)
gross_ltm     = 797.9e6                       # LTM gross profit
gm_ltm        = gross_ltm / rev_ltm           # 62.7%
op_loss_ltm   = -252.9e6                      # Operating loss
ebitda_ltm    = -118.5e6

print(f"\n── Current Market Snapshot ──")
print(f"  Share Price:      ${share_price:.2f}")
print(f"  Market Cap:       ${mktcap/1e9:.2f}B")
print(f"  Net Debt:         ${net_debt/1e9:.2f}B")
print(f"  Enterprise Value: ${ev/1e9:.2f}B")
print(f"  LTM Revenue:      ${rev_ltm/1e9:.2f}B")
print(f"  LTM Gross Margin: {gm_ltm*100:.1f}%")
print(f"  EV/LTM Revenue:   {ev/rev_ltm:.2f}x")
print(f"  P/S (LTM):        {mktcap/rev_ltm:.2f}x")

# ── Revenue Growth History ───────────────────────────────────────
print(f"\n── Revenue Growth History ──")
rev_hist = {2022: 320.7, 2023: 531.8, 2024: 693.4, 2025: 1271.8}
for yr, rev in rev_hist.items():
    if yr > 2022:
        prev = list(rev_hist.values())[list(rev_hist.keys()).index(yr)-1]
        growth = (rev/prev - 1)*100
        print(f"  {yr}: ${rev:.0f}M  (+{growth:.1f}% YoY)")
    else:
        print(f"  {yr}: ${rev:.0f}M  (base)")

# ── Comparable Company Analysis ──────────────────────────────────
print(f"\n── Comparable Company Analysis (EV/NTM Revenue) ──")
comps = [
    # Company          Ticker  MktCap_B  Rev_LTM_M  RevGrow%  GM%   EV_Rev
    ("Guardant Health",   "GH",    12.32,    982,      39.4,   64.5,  13.06),
    ("Exact Sciences",   "EXAS",   19.73,   3247,      23.1,   69.7,   6.56),
    ("Illumina",         "ILMN",   20.56,   4343,       5.0,   68.2,   4.95),
    ("Veracyte",         "VCYT",    2.89,    517,      18.5,   72.5,   4.88),
    ("Recursion Pharma", "RXRX",    1.91,     75,     681.7,    0.0,  17.01),
    ("Schrödinger",      "SDGR",    0.89,    256,      -1.2,   55.7,   2.36),
]
df_comps = pd.DataFrame(comps, columns=["Company","Ticker","MktCap($B)","Rev($M)","RevGrow%","GM%","EV/Rev"])
print(df_comps.to_string(index=False))

# Median EV/Rev of high-growth peers (GH, EXAS, VCYT)
peer_ev_rev = [13.06, 6.56, 4.88]
median_ev_rev = np.median(peer_ev_rev)
mean_ev_rev   = np.mean(peer_ev_rev)
print(f"\n  Peer Median EV/Revenue: {median_ev_rev:.2f}x")
print(f"  Peer Mean EV/Revenue:   {mean_ev_rev:.2f}x")

# NTM Revenue estimate (analyst consensus ~$1.594B)
ntm_rev = 1594e6
print(f"\n  TEM NTM Revenue Estimate: ${ntm_rev/1e9:.2f}B (+25.3% YoY)")

# Implied EV and price at different multiples
print(f"\n  Implied Price at Different EV/NTM Revenue Multiples:")
print(f"  {'Multiple':>10}  {'Implied EV':>12}  {'Implied Price':>14}  {'Upside/Down':>12}")
for mult in [5, 6, 7, 8, 10, 12, 15]:
    impl_ev = mult * ntm_rev
    impl_price = (impl_ev - net_debt) / shares_out
    updown = (impl_price / share_price - 1) * 100
    print(f"  {mult:.0f}x          ${impl_ev/1e9:>8.2f}B    ${impl_price:>10.2f}    {updown:>+9.1f}%")

# ── DCF Analysis ─────────────────────────────────────────────────
print(f"\n── DCF Sensitivity Analysis (Bull/Base/Bear) ──")
scenarios = {
    "Bull 🐂": {
        "rev_cagr_3yr": 0.28,   # 28% CAGR through 2028
        "rev_cagr_term": 0.15,  # terminal growth 15%
        "terminal_fcf_margin": 0.20,
        "discount_rate": 0.10,
        "terminal_ev_rev": 10,
    },
    "Base 📊": {
        "rev_cagr_3yr": 0.22,
        "rev_cagr_term": 0.12,
        "terminal_fcf_margin": 0.15,
        "discount_rate": 0.12,
        "terminal_ev_rev": 7,
    },
    "Bear 🐻": {
        "rev_cagr_3yr": 0.15,
        "rev_cagr_term": 0.08,
        "terminal_fcf_margin": 0.10,
        "discount_rate": 0.14,
        "terminal_ev_rev": 4,
    },
}

# Using terminal EV/Revenue approach (more appropriate for high-growth company)
print(f"\n  Terminal EV/Revenue approach (3-year price target):")
print(f"  {'Scenario':>10}  {'2028E Rev':>12}  {'EV Mult':>8}  {'2028 EV':>10}  {'Disc. Price':>12}  {'Target':>8}  {'Upside':>8}")
for name, s in scenarios.items():
    rev_2028 = rev_ltm * (1 + s["rev_cagr_3yr"])**3
    ev_2028 = rev_2028 * s["terminal_ev_rev"]
    disc_ev = ev_2028 / (1 + s["discount_rate"])**3
    target_price = (disc_ev - net_debt) / shares_out
    upside = (target_price / share_price - 1) * 100
    print(f"  {name:>10}  ${rev_2028/1e9:>8.2f}B    {s['terminal_ev_rev']:>5.0f}x  ${ev_2028/1e9:>7.2f}B  ${disc_ev/1e9:>9.2f}B  ${target_price:>6.2f}  {upside:>+6.1f}%")

# ── Quarterly Progress ────────────────────────────────────────────
print(f"\n── Quarterly Revenue & Margin Progress (2025) ──")
quarterly = [
    ("Q1 2025", 255.7, 155.2, -105.6, -74.0),
    ("Q2 2025", 314.6, 195.0,  +44.2,  +9.1),
    ("Q3 2025", 334.2, 209.9, -119.8, -38.8),
    ("Q4 2025", 367.2, 237.7,  -36.8, -14.8),
]
print(f"  {'Quarter':>10}  {'Revenue':>10}  {'GrossProfit':>12}  {'GM%':>6}  {'OpCF':>10}  {'EBITDA':>10}")
for q, rev, gp, ocf, ebitda in quarterly:
    gm = gp/rev*100
    print(f"  {q:>10}  ${rev:>7.1f}M    ${gp:>8.1f}M  {gm:>5.1f}%  ${ocf:>+7.1f}M  ${ebitda:>+7.1f}M")
print(f"  Note: Q2 2025 achieved EBITDA and Operating CF breakeven — KEY MILESTONE")

# ── Key Investment Metrics Summary ────────────────────────────────
print(f"\n── Key Investment Decision Metrics ──")
metrics = [
    ("Current P/S (LTM)",        f"{mktcap/rev_ltm:.2f}x",     "High but justified by 83% growth"),
    ("Current EV/Revenue (LTM)", f"{ev/rev_ltm:.2f}x",          "Premium vs peers; inline w/ GH"),
    ("Forward P/S (NTM)",        f"{mktcap/ntm_rev:.2f}x",      "More reasonable at ~5.8x"),
    ("Gross Margin Trend",        "40.6%→53.8%→55.0%→62.7%",    "Strong expansion, approaching SaaS-like"),
    ("Insider Ownership",         "39.2%",                        "Very high, aligns founder w/ shareholders"),
    ("Institutional Ownership",   "54.3%",                        "Broad institutional backing"),
    ("Q2'25 EBITDA Breakeven",    "Achieved",                     "First EBITDA+ quarter"),
    ("Net Debt/Revenue",          f"{634/1271.8:.2f}x",           "Elevated after 2025 acquisitions"),
]
for metric, value, note in metrics:
    print(f"  {metric:<30}: {value:<25} ({note})")

print(f"\nAnalysis complete. See research.md for full report.")
