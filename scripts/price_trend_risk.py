"""
Stock Research: Price Trend & Risk Alert Analysis
Usage: python price_trend_risk.py <TICKER>

Outputs:
  A. 近期走势分析
     - Moving averages (MA5/20/60/200) & price position
     - RSI-14, MACD(12,26,9)
     - Volume trend (5d vs 20d avg)
     - Performance vs S&P 500 (1m / 3m / 6m / 1y)
     - Trend classification & key support/resistance
     - 52-week range position

  B. 近期风险提示
     - Earnings calendar (next / days until)
     - Short interest & short ratio
     - Analyst rating momentum (recent upgrades vs downgrades)
     - Insider sell acceleration (30d vs 90d)
     - Cash runway (quarters of burn remaining)
     - Implied volatility signal (options chain)
     - Automated risk flags with severity levels
"""

import yfinance as yf
import pandas as pd
import numpy as np
import sys
from datetime import datetime, timedelta, timezone

# ── Helper ───────────────────────────────────────────────────────────────────

def _rsi(close: pd.Series, period: int = 14) -> float:
    delta = close.diff()
    gain  = delta.clip(lower=0)
    loss  = -delta.clip(upper=0)
    avg_g = gain.ewm(com=period - 1, min_periods=period).mean()
    avg_l = loss.ewm(com=period - 1, min_periods=period).mean()
    rs    = avg_g / avg_l.replace(0, np.nan)
    rsi   = 100 - (100 / (1 + rs))
    return float(rsi.iloc[-1])


def _macd(close: pd.Series, fast=12, slow=26, signal=9):
    ema_fast   = close.ewm(span=fast,   adjust=False).mean()
    ema_slow   = close.ewm(span=slow,   adjust=False).mean()
    macd_line  = ema_fast - ema_slow
    signal_line= macd_line.ewm(span=signal, adjust=False).mean()
    histogram  = macd_line - signal_line
    return float(macd_line.iloc[-1]), float(signal_line.iloc[-1]), float(histogram.iloc[-1])


def _ma(close: pd.Series, n: int):
    if len(close) < n:
        return None
    return float(close.rolling(n).mean().iloc[-1])


def _perf(hist: pd.DataFrame, days: int) -> float | None:
    if len(hist) < days:
        return None
    end   = float(hist['Close'].iloc[-1])
    start = float(hist['Close'].iloc[-days])
    return (end / start - 1) * 100


def _level(label: str, sev: str) -> str:
    icons = {'HIGH': '🔴', 'MED': '🟡', 'LOW': '🟢', 'INFO': 'ℹ️'}
    return f"  {icons.get(sev, '⚪')} [{sev:4s}] {label}"


# ── Main ─────────────────────────────────────────────────────────────────────

def run_trend_risk(ticker_sym: str):
    t    = yf.Ticker(ticker_sym)
    info = t.info

    # ── Fetch price history ──────────────────────────────────────────────────
    hist_1y = t.history(period="1y")
    hist_3m = hist_1y.iloc[-63:] if len(hist_1y) >= 63 else hist_1y

    spy     = yf.Ticker("SPY").history(period="1y")
    close   = hist_1y['Close']
    vol     = hist_1y['Volume']
    price   = float(close.iloc[-1])

    print(f"\n{'='*70}")
    print(f"  近期走势分析 & 风险提示 — {ticker_sym}")
    print(f"  分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}  |  当前价格: ${price:.2f}")
    print(f"{'='*70}")

    # ════════════════════════════════════════════════════════════════════════
    # A. 近期走势分析
    # ════════════════════════════════════════════════════════════════════════
    print(f"\n{'─'*70}")
    print(f"  A. 近期走势分析 (Price Trend Analysis)")
    print(f"{'─'*70}")

    # ── A1: 52 周区间定位 ────────────────────────────────────────────────
    high_52 = float(hist_1y['High'].max())
    low_52  = float(hist_1y['Low'].min())
    pct_from_high = (price / high_52 - 1) * 100
    pct_from_low  = (price / low_52  - 1) * 100
    range_pos     = (price - low_52) / (high_52 - low_52) * 100  # 0%=at low, 100%=at high

    bar_width = 30
    bar_pos   = int(range_pos / 100 * bar_width)
    bar       = '─' * bar_pos + '◆' + '─' * (bar_width - bar_pos)

    print(f"\n── 52周价格区间 ──")
    print(f"  低点 ${low_52:.2f}  [{bar}]  高点 ${high_52:.2f}")
    print(f"  当前 ${price:.2f}  |  区间位置: {range_pos:.1f}%  "
          f"|  距高点: {pct_from_high:+.1f}%  |  距低点: {pct_from_low:+.1f}%")

    # ── A2: 均线体系 ─────────────────────────────────────────────────────
    ma5   = _ma(close, 5)
    ma20  = _ma(close, 20)
    ma60  = _ma(close, 60)
    ma200 = _ma(close, 200)

    print(f"\n── 均线体系 (Moving Averages) ──")
    for label, ma in [("MA5  ", ma5), ("MA20 ", ma20), ("MA60 ", ma60), ("MA200", ma200)]:
        if ma is None:
            print(f"  {label}: 数据不足")
            continue
        diff   = (price / ma - 1) * 100
        status = "上方 ▲" if price > ma else "下方 ▼"
        print(f"  {label}: ${ma:>8.2f}  |  价格在均线{status}  {diff:>+6.2f}%")

    # Trend classification
    ma_above = sum(1 for ma in [ma5, ma20, ma60, ma200] if ma and price > ma)
    if   ma_above == 4: trend_label = "强势上行 ▲▲"
    elif ma_above == 3: trend_label = "温和上行 ▲"
    elif ma_above == 2: trend_label = "震荡整理 ↔"
    elif ma_above == 1: trend_label = "温和下行 ▼"
    else:               trend_label = "弱势下行 ▼▼"
    print(f"\n  → 综合趋势判断: {trend_label}（价格位于 {ma_above}/4 条均线上方）")

    # ── A3: RSI & MACD ───────────────────────────────────────────────────
    print(f"\n── 技术指标 ──")
    try:
        rsi = _rsi(close)
        if   rsi >= 70: rsi_label = "超买区间 ⚠️"
        elif rsi <= 30: rsi_label = "超卖区间 📈"
        elif rsi >= 55: rsi_label = "偏强"
        elif rsi <= 45: rsi_label = "偏弱"
        else:           rsi_label = "中性"
        print(f"  RSI(14):  {rsi:>6.1f}  →  {rsi_label}")
    except Exception:
        print("  RSI: 计算失败")

    try:
        macd_val, sig_val, hist_val = _macd(close)
        macd_cross = "金叉 ▲ (MACD上穿信号线)" if hist_val > 0 else "死叉 ▼ (MACD下穿信号线)"
        print(f"  MACD:     {macd_val:>+7.3f}  |  Signal: {sig_val:>+7.3f}  |  Hist: {hist_val:>+7.3f}  →  {macd_cross}")
    except Exception:
        print("  MACD: 计算失败")

    # ── A4: 成交量 ────────────────────────────────────────────────────────
    print(f"\n── 成交量趋势 ──")
    try:
        vol_5d  = float(vol.iloc[-5:].mean())
        vol_20d = float(vol.iloc[-20:].mean())
        vol_ratio = vol_5d / vol_20d
        if   vol_ratio > 1.5:  vol_label = "放量 (近5日均量 > 20日均量 +50%)"
        elif vol_ratio > 1.1:  vol_label = "温和放量"
        elif vol_ratio > 0.9:  vol_label = "平量"
        else:                  vol_label = "缩量"
        print(f"  近5日均量:  {vol_5d:>12,.0f}")
        print(f"  近20日均量: {vol_20d:>12,.0f}")
        print(f"  量比(5/20): {vol_ratio:>8.2f}x  →  {vol_label}")
    except Exception:
        print("  成交量数据不足")

    # ── A5: 相对表现 vs S&P 500 ──────────────────────────────────────────
    print(f"\n── 相对表现 vs S&P 500 (SPY) ──")
    periods = [(21, "1个月"), (63, "3个月"), (126, "6个月"), (252, "1年")]
    print(f"  {'周期':>8}  {'本股':>8}  {'SPY':>8}  {'超额收益':>10}  {'评级':>6}")
    for days, label in periods:
        stk_perf = _perf(hist_1y, days)
        spy_perf = _perf(spy, days)
        if stk_perf is None or spy_perf is None:
            print(f"  {label:>8}  {'N/A':>8}  {'N/A':>8}  {'N/A':>10}")
            continue
        alpha = stk_perf - spy_perf
        rating = "跑赢 ✓" if alpha > 0 else "跑输 ✗"
        print(f"  {label:>8}  {stk_perf:>+7.1f}%  {spy_perf:>+7.1f}%  {alpha:>+9.1f}%  {rating}")

    # ── A6: 关键支撑/压力位 ────────────────────────────────────────────────
    print(f"\n── 关键支撑 / 压力位（近3个月日线，基于均线与近期高低点）──")
    recent = hist_1y.iloc[-63:]
    supports    = sorted({ma20, ma60, float(recent['Low'].quantile(0.15))}, reverse=False)
    resistances = sorted({ma200 or high_52, float(recent['High'].quantile(0.85)), high_52}, reverse=False)
    supports    = [s for s in supports if s and s < price]
    resistances = [r for r in resistances if r and r > price]
    if supports:
        print(f"  支撑位: " + "  /  ".join(f"${s:.2f}" for s in supports[:3]))
    if resistances:
        print(f"  压力位: " + "  /  ".join(f"${r:.2f}" for r in resistances[:3]))

    # ════════════════════════════════════════════════════════════════════════
    # B. 近期风险提示
    # ════════════════════════════════════════════════════════════════════════
    print(f"\n{'─'*70}")
    print(f"  B. 近期风险提示 (Risk Alerts)")
    print(f"{'─'*70}\n")

    flags = []   # (severity, message)  severity: HIGH / MED / LOW / INFO

    # ── B1: 下次财报日期 ────────────────────────────────────────────────────
    print("── 财报日历 ──")
    try:
        cal = t.calendar
        if cal is not None:
            # calendar is a dict in newer yfinance versions
            if isinstance(cal, dict):
                earn_date = cal.get('Earnings Date', [None])[0]
            elif hasattr(cal, 'empty') and not cal.empty:
                earn_date = cal.loc['Earnings Date'].iloc[0] if 'Earnings Date' in cal.index else None
            else:
                earn_date = None

            if earn_date:
                # Normalize to datetime
                if hasattr(earn_date, 'date'):
                    earn_dt = earn_date.date()
                else:
                    earn_dt = pd.Timestamp(earn_date).date()
                today     = datetime.now().date()
                days_left = (earn_dt - today).days
                print(f"  下次财报日: {earn_dt}  ({days_left} 天后)")
                if   0 <= days_left <= 14:
                    flags.append(('HIGH', f"财报即将公布（{days_left}天后，{earn_dt}），波动风险高"))
                elif 0 <= days_left <= 30:
                    flags.append(('MED',  f"财报将于 {days_left} 天后公布（{earn_dt}）"))
                elif days_left < 0:
                    print(f"  （最近财报已于 {-days_left} 天前公布）")
            else:
                print("  财报日期未披露")
        else:
            print("  财报日历数据不可用")
    except Exception as e:
        print(f"  财报日历获取失败: {e}")

    # ── B2: 做空数据 ─────────────────────────────────────────────────────
    print(f"\n── 做空数据 (Short Interest) ──")
    short_ratio   = info.get('shortRatio',       None)
    short_pct_fl  = info.get('shortPercentOfFloat', None)
    shares_short  = info.get('sharesShort',      None)
    if short_ratio:
        print(f"  空头回补天数 (Short Ratio): {short_ratio:.1f} 天")
        if short_ratio > 10:
            flags.append(('HIGH', f"做空比例极高（回补需 {short_ratio:.1f} 天），小心空头轧杀或加速下跌"))
        elif short_ratio > 5:
            flags.append(('MED',  f"做空比例偏高（回补需 {short_ratio:.1f} 天）"))
    if short_pct_fl:
        pct = short_pct_fl * 100
        print(f"  流通股中做空比例:          {pct:.1f}%")
        if pct > 20:
            flags.append(('HIGH', f"做空比例极高 ({pct:.1f}% of float)"))
        elif pct > 10:
            flags.append(('MED',  f"做空比例较高 ({pct:.1f}% of float)"))
    if shares_short:
        print(f"  做空股数:                  {shares_short:,.0f} 股")
    if not short_ratio and not short_pct_fl:
        print("  做空数据不可用")

    # ── B3: 分析师评级动向 ────────────────────────────────────────────────
    print(f"\n── 分析师评级动向 (近3个月) ──")
    try:
        recs = t.recommendations
        if recs is not None and not recs.empty:
            # Recent 3 months
            three_mo_ago = pd.Timestamp.now(tz='UTC') - pd.Timedelta(days=90)
            index_tz = getattr(recs.index, 'tz', None)
            if index_tz is None:
                recent_recs = recs.iloc[-15:]
            else:
                recent_recs = recs[recs.index >= three_mo_ago]

            if not recent_recs.empty:
                # New yfinance format (period-based summary)
                if 'period' in recent_recs.columns:
                    latest = recent_recs.iloc[0]
                    sb = int(latest.get('strongBuy', 0))
                    b  = int(latest.get('buy', 0))
                    h  = int(latest.get('hold', 0))
                    s  = int(latest.get('sell', 0))
                    ss = int(latest.get('strongSell', 0))
                    total = sb + b + h + s + ss
                    bull  = sb + b
                    bear  = s + ss
                    print(f"  当前评级分布: 强买{sb} 买{b} 持有{h} 卖{s} 强卖{ss}  (共{total}家)")
                    consensus_pct = bull / total * 100 if total else 0
                    if   consensus_pct >= 70: cons_label = "看多共识强 ✓"
                    elif consensus_pct >= 50: cons_label = "温和看多"
                    elif consensus_pct >= 30: cons_label = "分歧较大"
                    else:                     cons_label = "看空倾向 ⚠️"
                    print(f"  看多比例: {consensus_pct:.0f}%  →  {cons_label}")
                    if bear > bull:
                        flags.append(('MED', f"分析师评级偏空（卖出/强卖 {bear} 家 > 买入 {bull} 家）"))
                else:
                    # Older format with action column
                    if 'Action' in recent_recs.columns:
                        upgrades   = (recent_recs['Action'] == 'up').sum()
                        downgrades = (recent_recs['Action'] == 'down').sum()
                        print(f"  近3月评级变动: 上调 {upgrades} 次  |  下调 {downgrades} 次")
                        if downgrades > upgrades + 1:
                            flags.append(('MED', f"近期分析师下调评级 ({downgrades}次) 多于上调 ({upgrades}次)"))
                    else:
                        print(f"  近期共 {len(recent_recs)} 条评级记录")
            else:
                print("  近3个月无新评级")
    except Exception as e:
        print(f"  评级数据获取失败: {e}")

    # ── B4: 内部人减持加速度 ─────────────────────────────────────────────
    print(f"\n── 内部人减持加速度 ──")
    try:
        ins = t.insider_transactions
        if ins is not None and not ins.empty:
            now = pd.Timestamp.now(tz='UTC')
            ins['Start Date'] = pd.to_datetime(ins['Start Date'], utc=True, errors='coerce')
            ins_30d  = ins[ins['Start Date'] >= now - pd.Timedelta(days=30)]
            ins_90d  = ins[ins['Start Date'] >= now - pd.Timedelta(days=90)]

            def sum_sells(df):
                mask = df['Text'].str.contains('Sale', na=False)
                vals = df.loc[mask, 'Value'].fillna(0)
                return float(vals.sum()), int(mask.sum())

            val_30d, n_30d = sum_sells(ins_30d)
            val_90d, n_90d = sum_sells(ins_90d)
            monthly_90d = val_90d / 3  # avg per month over 3 months

            print(f"  近30天内部人卖出: ${val_30d:>12,.0f}  ({n_30d} 笔)")
            print(f"  近90天内部人卖出: ${val_90d:>12,.0f}  ({n_90d} 笔，月均 ${monthly_90d:,.0f})")

            if val_30d > 0 and monthly_90d > 0:
                accel = val_30d / monthly_90d
                if   accel > 3.0:
                    flags.append(('HIGH', f"内部人减持近期明显加速（近30天是过去3月月均的 {accel:.1f}x）"))
                elif accel > 1.5:
                    flags.append(('MED',  f"内部人减持近期有所加速（{accel:.1f}x 月均）"))
                else:
                    print(f"  减持节奏稳定（近30天/月均比率: {accel:.1f}x）")
    except Exception as e:
        print(f"  内部人交易数据获取失败: {e}")

    # ── B5: 现金跑道 ──────────────────────────────────────────────────────
    print(f"\n── 现金跑道 (Cash Runway) ──")
    try:
        cash     = info.get('totalCash', 0) or 0
        fcf_ann  = info.get('freeCashflow', 0) or 0   # negative = burning cash
        op_cf    = info.get('operatingCashflow', 0) or 0

        if cash > 0:
            print(f"  现金及等价物: ${cash/1e9:.2f}B")
        if fcf_ann < 0:
            burn_q    = abs(fcf_ann) / 4          # quarterly burn
            quarters  = cash / burn_q if burn_q > 0 else 999
            print(f"  年度FCF:      ${fcf_ann/1e6:+.0f}M  （净烧钱）")
            print(f"  季度烧钱:     ${burn_q/1e6:.0f}M/季度")
            print(f"  现金跑道:     约 {quarters:.1f} 个季度（{quarters/4:.1f} 年）")
            if   quarters < 4:
                flags.append(('HIGH', f"现金跑道不足1年（{quarters:.1f}季度），再融资风险高"))
            elif quarters < 8:
                flags.append(('MED',  f"现金跑道约 {quarters:.1f} 季度（{quarters/4:.1f}年），需关注融资计划"))
            else:
                print(f"  → 现金跑道充裕，无近期融资压力")
        else:
            print(f"  FCF为正（${fcf_ann/1e6:+.0f}M），无现金跑道风险")
    except Exception:
        print("  现金跑道数据不足")

    # ── B6: 波动率 ──────────────────────────────────────────────────────
    print(f"\n── 波动率 (Volatility) ──")
    try:
        returns   = close.pct_change().dropna()
        vol_30d   = float(returns.iloc[-21:].std() * np.sqrt(252) * 100)
        vol_90d   = float(returns.iloc[-63:].std() * np.sqrt(252) * 100) if len(returns) >= 63 else None
        iv_high   = info.get('impliedSharesOutstanding', None)  # not IV, fallback
        print(f"  历史波动率(30日年化): {vol_30d:.1f}%")
        if vol_90d:
            print(f"  历史波动率(90日年化): {vol_90d:.1f}%")
        if vol_30d > 80:
            flags.append(('HIGH', f"历史波动率极高（{vol_30d:.0f}% 年化），价格剧烈波动风险"))
        elif vol_30d > 50:
            flags.append(('MED',  f"历史波动率偏高（{vol_30d:.0f}% 年化）"))

        # Fetch implied volatility from options if available
        try:
            opts = t.option_chain(t.options[0])  # nearest expiry
            atm_idx = (opts.calls['strike'] - price).abs().idxmin()
            iv = opts.calls.loc[atm_idx, 'impliedVolatility'] * 100
            print(f"  隐含波动率(近月ATM):  {iv:.1f}%")
            if iv > 80:
                flags.append(('HIGH', f"期权隐含波动率极高（{iv:.0f}%），市场预期大幅波动"))
            elif iv > 50:
                flags.append(('MED',  f"期权隐含波动率偏高（{iv:.0f}%）"))
        except Exception:
            pass   # options data not always available
    except Exception as e:
        print(f"  波动率计算失败: {e}")

    # ── B7: 估值风险（当前倍数过高预警）───────────────────────────────────
    ps_ratio  = info.get('priceToSalesTrailing12Months', 0) or 0
    rev_growth = info.get('revenueGrowth', 0) or 0
    peg_like   = ps_ratio / (rev_growth * 100) if rev_growth > 0 and ps_ratio > 0 else None

    if ps_ratio > 15:
        flags.append(('HIGH', f"P/S 比率极高 ({ps_ratio:.1f}x)，需要极高增速才能支撑估值"))
    elif ps_ratio > 10:
        flags.append(('MED',  f"P/S 比率偏高 ({ps_ratio:.1f}x)"))
    if peg_like and peg_like > 0.5:
        flags.append(('MED',  f"PS/Growth 比率偏高 ({peg_like:.2f}x)，增速难以覆盖当前估值"))

    # ── B8: 价格动量异常 ─────────────────────────────────────────────────
    perf_1m = _perf(hist_1y, 21)
    if perf_1m is not None:
        if perf_1m < -20:
            flags.append(('HIGH', f"近1个月跌幅 {perf_1m:.1f}%，触发技术性恐慌阈值"))
        elif perf_1m < -10:
            flags.append(('MED',  f"近1个月跌幅 {perf_1m:.1f}%，短期动量偏弱"))
        elif perf_1m > 30:
            flags.append(('MED',  f"近1个月涨幅 {perf_1m:.1f}%，短期超买风险"))

    # ── 汇总风险提示 ─────────────────────────────────────────────────────
    print(f"\n{'─'*70}")
    print(f"  风险提示汇总 ({len(flags)} 项)")
    print(f"{'─'*70}")
    if not flags:
        print(_level("未发现明显近期风险信号", "INFO"))
    else:
        sev_order = {'HIGH': 0, 'MED': 1, 'LOW': 2, 'INFO': 3}
        for sev, msg in sorted(flags, key=lambda x: sev_order.get(x[0], 9)):
            print(_level(msg, sev))

    high_count = sum(1 for sev, _ in flags if sev == 'HIGH')
    med_count  = sum(1 for sev, _ in flags if sev == 'MED')
    print(f"\n  风险等级概览: 🔴 高风险 {high_count} 项  |  🟡 中风险 {med_count} 项  |  🟢 低/无风险")
    print()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python price_trend_risk.py <TICKER>")
        sys.exit(1)
    run_trend_risk(sys.argv[1].upper())
