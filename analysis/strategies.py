"""Backtest the shortlisted NIFTY strategies on nifty_data/nifty_15m_ohlc.csv for any date range.

Strategies (defaults chosen on 2017-2022 data, then checked on 2023-2026 unseen data):

  P1  BB-DIP     positional long : close below lower Bollinger band (%b < 0.1) while close > SMA200
                                   -> buy next 9:15 open; exit next open after the first close above entry;
                                   hard stop 4 x ATR14 below entry; time stop 10 sessions.
  P2  RSI3-DIP   positional long : RSI(3) < 15 while close > SMA200
                                   -> buy next open; exit next open after a close > entry + 0.25 x ATR14;
                                   hard stop 4 x ATR14; time stop 10 sessions.
  P1+P2          either signal (one position at a time).
  P1-TIGHT       P1 with a 2 x ATR14 stop (smaller worst loss, slightly lower win %).
  I1  GAP-FADE   intraday        : open gaps >= 0.5% from previous close, the 9:15 candle closes AGAINST
                                   the gap, and the fade is in the SMA50 trend direction -> enter at 9:30;
                                   target = 20% of the way back to previous close; stop = 9:15 candle high/low;
                                   exit 3:30 if neither is hit.
  I0  C1-BREAK   intraday        : the original rule (first close beyond C1, stop = close beyond opposite C1).
  I0-SCALP       intraday        : C1 break in SMA20/50 trend at #2, target 0.15 x C1 range, hard stop opposite
                                   C1. Shown as a WARNING: ~85% win rate but loses money.

Daily bars (close, high, low, and the SMA / RSI / ATR / %b built on them) come from the official
daily file nifty_daily_ohlc.csv; intraday candles, entries and stops come from the 15-min file.

Assumptions: signals use only data known at the time; stops are hard (intrabar), and if a 15-min candle
touches both stop and target the stop is assumed first; positional entries/exits happen at the next
9:15 open (a gap through the stop exits at that open). Results in NIFTY index points, before costs
(use --cost to subtract points per round trip).

Usage
  python analysis/strategies.py --start 2017-01-01                 # all strategies, all data
  python analysis/strategies.py --start 2023-01-01 --only P1 P2    # selected strategies
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from official_ohlc import DAILY, read_ohlc  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ---------------------------------------------------------------- data
def load(csv15, csv_daily=DAILY):
    m = pd.read_csv(csv15)
    m['day'] = m['date'].str[:10]
    days = {d: g[['open', 'high', 'low', 'close']].to_numpy() for d, g in m.groupby('day', sort=True)}
    days = {d: v for d, v in days.items() if len(v) == 25}          # full sessions only
    dl = sorted(days)
    dy = pd.DataFrame({'open': [days[d][0, 0] for d in dl], 'high': [days[d][:, 1].max() for d in dl],
                       'low': [days[d][:, 2].min() for d in dl], 'close': [days[d][-1, 3] for d in dl]}, index=dl)
    off = read_ohlc(csv_daily)                                        # official daily bars win where present
    od = [d for d in dl if d in off]
    dy.loc[od, ['open', 'high', 'low', 'close']] = [off[d] for d in od]
    c = dy['close']
    for n in (5, 20, 50, 200):
        dy[f'sma{n}'] = c.rolling(n).mean()

    def rsi(s, n):
        d = s.diff()
        up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
        dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
        return 100 - 100 / (1 + up / dn)
    dy['rsi3'] = rsi(c, 3)
    tr = pd.concat([dy.high - dy.low, (dy.high - c.shift()).abs(), (dy.low - c.shift()).abs()], axis=1).max(axis=1)
    dy['atr14'] = tr.ewm(alpha=1 / 14, adjust=False).mean()
    mid, sd = c.rolling(20).mean(), c.rolling(20).std()
    dy['pctb'] = (c - (mid - 2 * sd)) / (4 * sd)
    return days, dl, dy


# ---------------------------------------------------------------- simulators
def intraday_exit(cd, k, side, stop, target):
    for j in range(k + 1, 25):
        h, l = cd[j, 1], cd[j, 2]
        if side > 0:
            if l <= stop: return stop, 'stop'
            if target is not None and h >= target: return target, 'target'
        else:
            if h >= stop: return stop, 'stop'
            if target is not None and l <= target: return target, 'target'
    return cd[24, 3], 'eod'


def run_positional(days, dl, dy, start, end, signal, exit_rule, atr_mult, max_days):
    trades, i = [], 200
    while i < len(dl) - 1:
        if start <= dl[i] <= end and signal(dy.iloc[i]):
            e_i = i + 1
            entry = days[dl[e_i]][0, 0]
            stop = entry - atr_mult * dy.atr14.iloc[i]
            x_i, px, why = None, None, None
            for j in range(e_i, len(dl)):
                cd = days[dl[j]]
                if j > e_i and cd[0, 0] <= stop:
                    x_i, px, why = j, cd[0, 0], 'gap-stop'; break
                if cd[:, 2].min() <= stop:
                    x_i, px, why = j, stop, 'stop'; break
                if j + 1 < len(dl) and (exit_rule(dy, j, entry) or j - e_i + 1 >= max_days):
                    x_i = j + 1; px = days[dl[x_i]][0, 0]
                    why = 'exit' if exit_rule(dy, j, entry) else 'time'; break
            if x_i is None:                                 # still open at end of data
                break
            trades.append(dict(signal_day=dl[i], entry_day=dl[e_i], exit_day=dl[x_i], side=1,
                               entry=entry, stop=round(stop, 2), exit=px, reason=why, days_held=x_i - e_i))
            i = x_i
        else:
            i += 1
    return trades


# ---------------------------------------------------------------- strategies
def p1_signal(r):  return r.close > r.sma200 and r.pctb < 0.1
def p2_signal(r):  return r.close > r.sma200 and r.rsi3 < 15
def exit_profit(dy, j, entry):   return dy.close.iloc[j] > entry
def exit_profit_plus(dy, j, entry): return dy.close.iloc[j] > entry + 0.25 * dy.atr14.iloc[j]


def gap_fade(days, dl, dy, start, end, gap_pct=0.5, fill=0.2):
    out = []
    for i in range(1, len(dl)):
        d = dl[i]
        if not (start <= d <= end) or np.isnan(dy.sma50.iloc[i - 1]): continue
        cd, pc = days[d], dy.close.iloc[i - 1]
        g = (cd[0, 0] - pc) / pc * 100
        if abs(g) < gap_pct: continue
        side = -1 if g > 0 else 1
        if (side < 0 and cd[0, 3] >= cd[0, 0]) or (side > 0 and cd[0, 3] <= cd[0, 0]): continue
        if side != (1 if pc > dy.sma50.iloc[i - 1] else -1): continue
        e = cd[0, 3]; stop = cd[0, 1] if side < 0 else cd[0, 2]
        tgt = e + side * fill * abs(e - pc)
        if abs(tgt - e) < 5: continue
        px, why = intraday_exit(cd, 0, side, stop, tgt)
        out.append(dict(signal_day=d, entry_day=d, exit_day=d, side=side, entry=e, stop=stop, exit=px, reason=why, days_held=0))
    return out


def c1_break(days, dl, dy, start, end):
    out = []
    for d in dl:
        if not (start <= d <= end): continue
        cd = days[d]; h1, l1 = cd[0, 1], cd[0, 2]
        for k in range(1, 25):
            side = 1 if cd[k, 3] > h1 else -1 if cd[k, 3] < l1 else 0
            if not side: continue
            e, px, why = cd[k, 3], cd[24, 3], 'eod'
            for j in range(k + 1, 25):
                if (side > 0 and cd[j, 3] < l1) or (side < 0 and cd[j, 3] > h1):
                    px, why = cd[j, 3], 'stop'; break
            out.append(dict(signal_day=d, entry_day=d, exit_day=d, side=side, entry=e, stop=l1 if side > 0 else h1, exit=px, reason=why, days_held=0))
            break
    return out


def c1_scalp(days, dl, dy, start, end, k_tgt=0.15):
    out = []
    for i in range(1, len(dl)):
        d = dl[i]
        if not (start <= d <= end) or np.isnan(dy.sma50.iloc[i - 1]): continue
        p = dy.iloc[i - 1]
        trend = 1 if p.close > p.sma20 > p.sma50 else -1 if p.close < p.sma20 < p.sma50 else 0
        cd = days[d]; h1, l1 = cd[0, 1], cd[0, 2]
        side = 1 if cd[1, 3] > h1 else -1 if cd[1, 3] < l1 else 0
        if not trend or side != trend: continue
        e = cd[1, 3]; stop = l1 if side > 0 else h1
        px, why = intraday_exit(cd, 1, side, stop, e + side * k_tgt * (h1 - l1))
        out.append(dict(signal_day=d, entry_day=d, exit_day=d, side=side, entry=e, stop=stop, exit=px, reason=why, days_held=0))
    return out


STRATEGIES = {
    'P1': ('BB-DIP (positional)', lambda D, s, e: run_positional(*D, s, e, p1_signal, exit_profit, 4.0, 10)),
    'P2': ('RSI3-DIP (positional)', lambda D, s, e: run_positional(*D, s, e, p2_signal, exit_profit_plus, 4.0, 10)),
    'P1+P2': ('BB or RSI3 dip (positional)', lambda D, s, e: run_positional(*D, s, e, lambda r: p1_signal(r) or p2_signal(r), exit_profit, 4.0, 10)),
    'P1-TIGHT': ('BB-DIP, 2xATR stop (positional)', lambda D, s, e: run_positional(*D, s, e, p1_signal, exit_profit, 2.0, 10)),
    'I1': ('GAP-FADE (intraday)', lambda D, s, e: gap_fade(*D, s, e)),
    'I0': ('C1-BREAK original rule (intraday)', lambda D, s, e: c1_break(*D, s, e)),
    'I0-SCALP': ('C1 scalp, tiny target - WARNING (intraday)', lambda D, s, e: c1_scalp(*D, s, e)),
}


# ---------------------------------------------------------------- metrics
def metrics(df, cost):
    if df.empty: return None
    p = df.pnl.to_numpy()
    eq = p.cumsum(); dd = (np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max()
    w, l = p[p > 0], p[p <= 0]
    streak = cur = 0
    for v in p:
        cur = cur + 1 if v <= 0 else 0; streak = max(streak, cur)
    return {'Trades': len(p), 'Win %': f"{len(w) / len(p) * 100:.1f}%", 'Avg win': f"{w.mean() if len(w) else 0:+.0f}",
            'Avg loss': f"{l.mean() if len(l) else 0:+.0f}", 'Exp/trade': f"{p.mean():+.1f}", 'Total pts': f"{p.sum():+.0f}",
            'Profit factor': f"{w.sum() / -l.sum():.2f}" if l.sum() < 0 else 'inf', 'Max DD': f"{dd:.0f}",
            'Worst trade': f"{p.min():+.0f}", 'Max losing streak': streak,
            'Stopped %': f"{df.reason.isin(['stop', 'gap-stop']).mean() * 100:.0f}%",
            'Avg days held': f"{df.days_held.mean():.1f}"}


def md_table(rows, first_col):
    cols = list(next(iter(rows.values())).keys())
    out = [f"| {first_col} | " + " | ".join(cols) + " |", "|---" * (len(cols) + 1) + "|"]
    out += [f"| {k} | " + " | ".join(str(v[c]) for c in cols) + " |" for k, v in rows.items()]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--csv', default=os.path.join(ROOT, 'nifty_data', 'nifty_15m_ohlc.csv'))
    ap.add_argument('--daily', default=DAILY, help='official daily OHLC file')
    ap.add_argument('--start', default='2017-01-01')
    ap.add_argument('--end', default='2099-12-31')
    ap.add_argument('--only', nargs='*', choices=list(STRATEGIES), help='run only these strategy codes')
    ap.add_argument('--cost', type=float, default=0.0, help='points deducted per round trip')
    ap.add_argument('--out', help='output folder (default nifty_data/strategies/<start>_<end>)')
    a = ap.parse_args()
    out = a.out or os.path.join(ROOT, 'nifty_data', 'strategies', f"{a.start}_{'latest' if a.end >= '2099' else a.end}")
    os.makedirs(out, exist_ok=True)

    D = load(a.csv, a.daily)
    summary, yearly, md = {}, {}, [f"# Strategy backtest {a.start} .. {a.end} (cost {a.cost} pts/trade)\n"]
    for code in (a.only or STRATEGIES):
        name, fn = STRATEGIES[code]
        df = pd.DataFrame(fn(D, a.start, a.end))
        if df.empty:
            print(f"{code}: no trades"); continue
        df['pnl'] = (df.exit - df.entry) * df.side - a.cost
        df.to_csv(os.path.join(out, f"{code}_trades.csv"), index=False)
        summary[f"{code} {name}"] = metrics(df, a.cost)
        df['year'] = df.entry_day.str[:4]
        yearly[code] = {y: f"{(g.pnl > 0).mean() * 100:.0f}% ({len(g)}) {g.pnl.sum():+.0f}" for y, g in df.groupby('year')}
    md += ["## Summary\n", md_table(summary, 'Strategy'), "\n## By year: win % (trades) total pts\n"]
    years = sorted({y for v in yearly.values() for y in v})
    yrows = {code: {y: v.get(y, '–') for y in years} for code, v in yearly.items()}
    md.append(md_table(yrows, 'Code'))
    text = "\n".join(md)
    with open(os.path.join(out, 'summary.md'), 'w', encoding='utf-8') as f:
        f.write(text)
    print(text); print(f"\nWrote {out}")


if __name__ == '__main__':
    main()
