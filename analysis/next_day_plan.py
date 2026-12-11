"""Next-day trade plan for NIFTY from the latest data in nifty_15m_ohlc.csv.

What each strategy needs, and when you can act:
  P1 / P2 (positional) : decided at the PREVIOUS day's close -> buy at the 9:15 OPEN. Nothing else needed.
  I1 GAP-FADE          : needs today's OPEN (gap size) + the 1st candle CLOSE (did it turn against the gap?)
                         -> entry at 9:30.
  C1 BREAKOUT          : needs the 1st candle HIGH / LOW -> entry when a later candle CLOSES beyond them
                         (best at #2-#3, with the next candle also closing outside).

Usage
  python analysis/next_day_plan.py                         # before the open: plan + levels
  python analysis/next_day_plan.py --c1 26010 26050 25980 25995
        # after 9:30: pass the 1st candle open high low close to get the exact intraday triggers
  python analysis/next_day_plan.py --asof 2026-12-10       # replay the plan as of an earlier day
"""
import argparse
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from strategies import ROOT, load, p1_signal, p2_signal, run_positional, exit_profit, exit_profit_plus  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--csv', default=os.path.join(ROOT, 'nifty_data', 'nifty_15m_ohlc.csv'))
ap.add_argument('--fut', default=os.path.join(ROOT, 'nifty_data', 'nifty_daily_fut_indicators.csv'))
ap.add_argument('--asof', help='use data up to and including this day (default: latest)')
ap.add_argument('--c1', nargs=4, type=float, metavar=('OPEN', 'HIGH', 'LOW', 'CLOSE'),
                help='1st candle (9:15-9:30) of the NEXT day, once it has closed')
a = ap.parse_args()

days, dl, dy = load(a.csv)
if a.asof:
    dl = [d for d in dl if d <= a.asof]; dy = dy.loc[dl]
last = dl[-1]; r = dy.iloc[-1]; cd = days[last]
pc, pdh, pdl = r.close, r.high, r.low
plch, plcl = cd[24, 1], cd[24, 2]


def line(t=''): print(t)


line(f"=== NIFTY plan for the next session after {last} ===\n")
line("Previous-day levels")
line(f"  Close {pc:.2f} | High (PDH) {pdh:.2f} | Low (PDL) {pdl:.2f} | last candle H {plch:.2f} / L {plcl:.2f}")
line(f"  SMA20 {r.sma20:.0f} | SMA50 {r.sma50:.0f} | SMA200 {r.sma200:.0f} | ATR14 {r.atr14:.0f} | RSI3 {r.rsi3:.1f} | BB %b {r.pctb:.2f}")
trend = 'UP' if pc > r.sma50 else 'DOWN'
line(f"  Trend: close {'>' if pc > r.sma200 else '<'} SMA200, {'>' if pc > r.sma50 else '<'} SMA50 -> intraday bias {trend}")
try:
    f = pd.read_csv(a.fut); f['day'] = f['date'].str[:10]; f = f[f.day <= last].iloc[-1]
    line(f"  Futures {f.day}: supertrend {'UP' if f.supertrend_dir > 0 else 'DOWN'}, ADX {f.adx_14:.0f}, "
         f"RSI14 {f.rsi_14:.0f}, OI build-up '{f.oi_buildup}'")
except Exception as e:  # futures file is optional context only
    line(f"  (futures indicators unavailable: {e})")

# ---------------- positional
line("\n[1] POSITIONAL  (decided at the previous close -> act at the 9:15 OPEN)")
for code, sig, ex in (('P1 BB-DIP', p1_signal, exit_profit), ('P2 RSI3-DIP', p2_signal, exit_profit_plus)):
    trades = run_positional(days, dl, dy, '2017-01-01', last, sig, ex, 4.0, 10)
    last_exit = trades[-1]['exit_day'] if trades else dl[0]
    # a signal after the last closed trade means a position is open (or opens tomorrow)
    open_sig = next((d for d in dl if d >= last_exit and sig(dy.loc[d]) and d < last), None) if last_exit < last else None
    if open_sig:
        e_day = dl[dl.index(open_sig) + 1]; entry = days[e_day][0, 0]
        stop = entry - 4 * dy.loc[open_sig].atr14
        tgt = entry + (0.25 * r.atr14 if code.startswith('P2') else 0)
        held = len(dl) - dl.index(e_day)
        line(f"  {code}: OPEN LONG since {e_day} @ {entry:.2f} | stop {stop:.2f} | exit at next open once a close > {tgt:.2f}"
             f" | held {held}/10 sessions")
    elif sig(r):
        line(f"  {code}: ✅ SIGNAL at {last} close -> BUY at next 9:15 OPEN | stop = open - {4 * r.atr14:.0f} pts (4xATR)"
             f" | exit next open after first close above entry{' + ' + format(0.25 * r.atr14, '.0f') if code.startswith('P2') else ''}")
    else:
        why = 'close < SMA200' if pc <= r.sma200 else (f"%b {r.pctb:.2f} (needs < 0.10)" if code.startswith('P1') else f"RSI3 {r.rsi3:.1f} (needs < 15)")
        line(f"  {code}: no trade ({why})")

# ---------------- intraday gap fade
g_up, g_dn = pc * 1.005, pc * 0.995
line("\n[2] I1 GAP-FADE  (needs the OPEN + 1st candle close -> entry at 9:30)")
line(f"  Active only if open >= {g_up:.2f} (gap-up 0.5%) or <= {g_dn:.2f} (gap-down 0.5%)")
if trend == 'UP':
    line(f"  Trend UP -> only the LONG fade is allowed: gap-DOWN open <= {g_dn:.2f} AND 1st candle closes GREEN")
    line(f"           buy at 9:30, stop = 1st candle low, target = 1st-candle close + 20% of the way to {pc:.2f}")
else:
    line(f"  Trend DOWN -> only the SHORT fade is allowed: gap-UP open >= {g_up:.2f} AND 1st candle closes RED")
    line(f"           short at 9:30, stop = 1st candle high, target = 1st-candle close - 20% of the way to {pc:.2f}")

# ---------------- intraday C1 breakout
line("\n[3] C1 BREAKOUT  (needs the 1st candle HIGH/LOW -> entry on a CLOSE beyond them)")
line("  Long  : a 15-min candle CLOSES above C1 high (best at #2-#3, next candle also closes above) | stop: close below C1 low")
line("  Short : a 15-min candle CLOSES below C1 low  (best at #2-#3, next candle also closes below)  | stop: close above C1 high")
line(f"  Prefer the gap direction; confirmation/targets: PDH {pdh:.2f} (long), PDL {pdl:.2f} (short)")
line("  Avoid: signal only at #4-#6, a wick trap on the other side first, or trading against the gap")

if a.c1:
    o, h, l, c = a.c1
    gap = (o - pc) / pc * 100
    line(f"\n=== With 1st candle O {o} H {h} L {l} C {c}  (gap {gap:+.2f}%, range {h - l:.0f} pts) ===")
    if gap >= 0.5 and c < o and trend == 'DOWN':
        line(f"  I1 ✅ SHORT at {c:.2f} | stop {h:.2f} | target {c - 0.2 * (c - pc):.2f}")
    elif gap <= -0.5 and c > o and trend == 'UP':
        line(f"  I1 ✅ LONG at {c:.2f} | stop {l:.2f} | target {c + 0.2 * (pc - c):.2f}")
    else:
        line("  I1: no trade (gap < 0.5%, 1st candle did not turn against the gap, or fade is against the trend)")
    side_gap = 'LONG' if gap > 0.2 else 'SHORT' if gap < -0.2 else 'either'
    line(f"  C1: LONG trigger = 15-min close > {h:.2f} (stop on close < {l:.2f}); "
         f"SHORT trigger = close < {l:.2f} (stop on close > {h:.2f}); gap favours {side_gap}")
    if h - l > 123:
        line("  C1 note: wide 1st candle (> 123 pts) -> lower win rate (48%), consider skipping")
else:
    line("\n(After 9:30, re-run with --c1 OPEN HIGH LOW CLOSE of the 1st candle for exact triggers.)")
