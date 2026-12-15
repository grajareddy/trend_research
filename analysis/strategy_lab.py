"""Strategy lab: search for high-win-rate NIFTY strategies with a hard stop loss.

Honest-testing rules used here
  * Parameters are tuned on the TRAIN period only, then frozen and re-tested on the TEST period.
  * Indicators that are only known after the close are used for the NEXT day (no look-ahead).
  * Positional trades: signal at the daily close, entry/exit at the NEXT day's 9:15 open.
  * Stops are hard (intrabar). If a 15-min candle touches both stop and target, the STOP is assumed first.
  * Results are in NIFTY index points, before brokerage/slippage (use --cost to subtract pts per round trip).
  * Daily bars and their indicators use the official daily file (nifty_daily_ohlc.csv); intraday
    candles, entries and stops use the 15-min file.

Usage
  python analysis/strategy_lab.py                       # train 2017-2022, test 2023-latest
  python analysis/strategy_lab.py --train-end 2021-12-31 --test-start 2022-01-01 --cost 2
"""
import argparse, itertools, os
import numpy as np
import pandas as pd
from official_ohlc import DAILY, read_ohlc   # analysis/ is on sys.path when any analysis script runs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--csv15', default=os.path.join(ROOT, 'nifty_data', 'nifty_15m_ohlc.csv'))
ap.add_argument('--daily', default=DAILY, help='official daily OHLC file')
ap.add_argument('--fut', default=os.path.join(ROOT, 'nifty_data', 'nifty_daily_fut_indicators.csv'))
ap.add_argument('--train-start', default='2017-01-01')
ap.add_argument('--train-end', default='2022-12-31')
ap.add_argument('--test-start', default='2023-01-01')
ap.add_argument('--test-end', default='2099-12-31')
ap.add_argument('--min-win', type=float, default=80.0, help='target win %% when choosing params')
ap.add_argument('--cost', type=float, default=0.0, help='points deducted per round trip')
ap.add_argument('--out', default=os.path.join(ROOT, 'nifty_data', 'strategy_lab'))
A = ap.parse_args()
os.makedirs(A.out, exist_ok=True)

# ------------------------------------------------------------------ data
m = pd.read_csv(A.csv15)
m['ts'] = pd.to_datetime(m['date'].str[:19])
m['day'] = m['ts'].dt.strftime('%Y-%m-%d')
DAYS = {d: g[['open', 'high', 'low', 'close']].to_numpy() for d, g in m.groupby('day', sort=True)}
DAYS = {d: v for d, v in DAYS.items() if len(v) == 25}          # full sessions only
dl = sorted(DAYS)

daily = pd.DataFrame({'open': [DAYS[d][0, 0] for d in dl], 'high': [DAYS[d][:, 1].max() for d in dl],
                      'low': [DAYS[d][:, 2].min() for d in dl], 'close': [DAYS[d][-1, 3] for d in dl]}, index=dl)
OFF = read_ohlc(A.daily)                                         # official daily bars win where present
_od = [d for d in dl if d in OFF]
daily.loc[_od, ['open', 'high', 'low', 'close']] = [OFF[d] for d in _od]
c = daily['close']
for n in (5, 10, 20, 50, 200):
    daily[f'sma{n}'] = c.rolling(n).mean()
def rsi(s, n):
    d = s.diff(); up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)
daily['rsi2'] = rsi(c, 2); daily['rsi3'] = rsi(c, 3); daily['rsi14'] = rsi(c, 14)
tr = pd.concat([daily.high - daily.low, (daily.high - c.shift()).abs(), (daily.low - c.shift()).abs()], axis=1).max(axis=1)
daily['atr14'] = tr.ewm(alpha=1 / 14, adjust=False).mean()
daily['downs'] = (c < c.shift()).astype(int).groupby((c >= c.shift()).cumsum()).cumsum()   # consecutive down closes
daily['ups'] = (c > c.shift()).astype(int).groupby((c <= c.shift()).cumsum()).cumsum()
bbm = c.rolling(20).mean(); bbs = c.rolling(20).std()
daily['pctb'] = (c - (bbm - 2 * bbs)) / (4 * bbs)

fut = pd.read_csv(A.fut)
fut['day'] = fut['date'].str[:10]
fut = fut.set_index('day')[['supertrend_dir', 'adx_14', 'oi_buildup', 'vol_ratio', 'plus_di_14', 'minus_di_14']]
daily = daily.join(fut, how='left')
P = daily.shift(1).add_prefix('p_')            # previous-day values, safe for intraday decisions
daily = daily.join(P)
IDX = {d: i for i, d in enumerate(dl)}


def period(d, which):
    return (A.train_start <= d <= A.train_end) if which == 'train' else (A.test_start <= d <= A.test_end)


# ------------------------------------------------------------------ simulators
def intraday_exit(cd, k, side, entry, stop, target):
    """Walk candles after k. Stop checked before target. Exit at last close otherwise."""
    for j in range(k + 1, 25):
        h, l = cd[j, 1], cd[j, 2]
        if side > 0:
            if l <= stop: return stop, 'stop'
            if h >= target: return target, 'target'
        else:
            if h >= stop: return stop, 'stop'
            if l <= target: return target, 'target'
    return cd[24, 3], 'eod'


def positional(entry_day_i, side, stop_dist, exit_fn, max_days):
    """Enter at open of day entry_day_i. Hard stop intrabar. exit_fn(i) checked at close -> exit next open."""
    d0 = dl[entry_day_i]; entry = DAYS[d0][0, 0]
    stop = entry - side * stop_dist
    for i in range(entry_day_i, min(entry_day_i + max_days, len(dl))):
        cd = DAYS[dl[i]]
        if i > entry_day_i and ((side > 0 and cd[0, 0] <= stop) or (side < 0 and cd[0, 0] >= stop)):
            return dl[i], cd[0, 0], 'gap-stop', i            # gapped through stop
        for j in range(25):
            if (side > 0 and cd[j, 2] <= stop) or (side < 0 and cd[j, 1] >= stop):
                return dl[i], stop, 'stop', i
        if exit_fn(i, entry) and i + 1 < len(dl):
            return dl[i + 1], DAYS[dl[i + 1]][0, 0], 'exit', i + 1
    i = min(entry_day_i + max_days, len(dl) - 1)
    return dl[i], DAYS[dl[i]][0, 0], 'time', i


# ------------------------------------------------------------------ strategies
# Each returns a list of trades: (entry_day, exit_day, side, entry, exit, reason)

def s_orb_trend(which, k_tgt, max_k, filt):
    """INTRADAY. C1 breakout only in the direction of the daily trend; target = k_tgt x C1 range; stop = opposite C1."""
    out = []
    for d in dl:
        if not period(d, which): continue
        r = daily.loc[d]
        if pd.isna(r.p_sma50): continue
        if filt == 'sma':   trend = 1 if (r.p_close > r.p_sma20 > r.p_sma50) else -1 if (r.p_close < r.p_sma20 < r.p_sma50) else 0
        elif filt == 'st':  trend = int(r.p_supertrend_dir) if not pd.isna(r.p_supertrend_dir) else 0
        else:               trend = 1 if r.p_close > r.p_sma200 else -1
        if trend == 0: continue
        cd = DAYS[d]; h1, l1 = cd[0, 1], cd[0, 2]; rng = h1 - l1
        for k in range(1, max_k):
            side = 1 if cd[k, 3] > h1 else -1 if cd[k, 3] < l1 else 0
            if side == 0: continue
            if side == trend:
                e = cd[k, 3]; stop = l1 if side > 0 else h1
                px, why = intraday_exit(cd, k, side, e, stop, e + side * k_tgt * rng)
                out.append((d, d, side, e, px, why))
            break
    return out


def s_trap_fade(which, k_tgt, max_k, filt):
    """INTRADAY. A candle wicks beyond C1H/C1L but CLOSES back inside -> fade it.
    Stop = that candle's extreme; target = k_tgt x risk."""
    out = []
    for d in dl:
        if not period(d, which): continue
        r = daily.loc[d]
        cd = DAYS[d]; h1, l1 = cd[0, 1], cd[0, 2]
        for k in range(1, max_k):
            if cd[k, 3] > h1 or cd[k, 3] < l1: break       # real breakout first -> no trade
            side = -1 if cd[k, 1] > h1 else 1 if cd[k, 2] < l1 else 0
            if side == 0: continue
            if filt == 'trend' and not pd.isna(r.p_sma50):
                trend = 1 if r.p_close > r.p_sma50 else -1
                if side != trend: break
            e = cd[k, 3]; stop = cd[k, 1] if side < 0 else cd[k, 2]
            risk = abs(e - stop)
            if risk < 5: break
            px, why = intraday_exit(cd, k, side, e, stop, e + side * k_tgt * risk)
            out.append((d, d, side, e, px, why)); break
    return out


def s_gap_fill(which, gap_pct, fill, filt):
    """INTRADAY. Gap >= gap_pct; if C1 closes AGAINST the gap, fade toward previous close.
    Entry C1 close, stop = C1 extreme, target = fill x distance to prev close."""
    out = []
    for d in dl:
        if not period(d, which) or IDX[d] == 0: continue
        r = daily.loc[d]; cd = DAYS[d]; pc = r.p_close
        g = (cd[0, 0] - pc) / pc * 100
        if abs(g) < gap_pct: continue
        side = -1 if g > 0 else 1
        if (side < 0 and cd[0, 3] >= cd[0, 0]) or (side > 0 and cd[0, 3] <= cd[0, 0]): continue   # C1 must turn
        if filt == 'trend' and not pd.isna(r.p_sma50):
            if side != (1 if r.p_close > r.p_sma50 else -1): continue
        e = cd[0, 3]; stop = cd[0, 1] if side < 0 else cd[0, 2]
        tgt = e + side * fill * abs(e - pc)
        if abs(tgt - e) < 5: continue
        px, why = intraday_exit(cd, 0, side, e, stop, tgt)
        out.append((d, d, side, e, px, why))
    return out


def s_rsi2(which, thr, atr_stop, max_days, exit_rule):
    """POSITIONAL (long only). Close > SMA200 and RSI(2) < thr -> buy next open.
    Exit when close > SMA5 (or first up close); hard stop atr_stop x ATR14; time stop max_days."""
    out = []; i = 200
    while i < len(dl) - 1:
        d = dl[i]; r = daily.iloc[i]
        if period(d, which) and r.close > r.sma200 and r.rsi2 < thr:
            if exit_rule == 'sma5': fn = lambda j, e=None: daily.close.iloc[j] > daily.sma5.iloc[j]
            else:                   fn = lambda j, e=None: daily.close.iloc[j] > daily.close.iloc[j - 1]
            xd, px, why, xi = positional(i + 1, 1, atr_stop * r.atr14, fn, max_days)
            out.append((dl[i + 1], xd, 1, DAYS[dl[i + 1]][0, 0], px, why)); i = xi
        i += 1
    return out


def s_down_days(which, n_down, atr_stop, max_days, filt):
    """POSITIONAL (long only). n_down consecutive lower closes while above SMA200 (or supertrend up)
    -> buy next open; exit after the first up close; hard ATR stop; time stop."""
    out = []; i = 200
    while i < len(dl) - 1:
        d = dl[i]; r = daily.iloc[i]
        ok = r.close > r.sma200 if filt == 'sma200' else (r.supertrend_dir == 1)
        if period(d, which) and ok and r.downs >= n_down:
            fn = lambda j, e=None: daily.close.iloc[j] > daily.close.iloc[j - 1]
            xd, px, why, xi = positional(i + 1, 1, atr_stop * r.atr14, fn, max_days)
            out.append((dl[i + 1], xd, 1, DAYS[dl[i + 1]][0, 0], px, why)); i = xi
        i += 1
    return out


def s_bb_revert(which, pctb, atr_stop, max_days, filt):
    """POSITIONAL (long only). Close below lower Bollinger band (%b < pctb) in an uptrend
    -> buy next open; exit when close > 20-day mid band or first up close; hard ATR stop."""
    out = []; i = 200
    while i < len(dl) - 1:
        d = dl[i]; r = daily.iloc[i]
        ok = r.close > r.sma200 if filt == 'sma200' else True
        if period(d, which) and ok and r.pctb < pctb:
            fn = lambda j, e=None: daily.close.iloc[j] > daily.close.iloc[j - 1]
            xd, px, why, xi = positional(i + 1, 1, atr_stop * r.atr14, fn, max_days)
            out.append((dl[i + 1], xd, 1, DAYS[dl[i + 1]][0, 0], px, why)); i = xi
        i += 1
    return out


STRATS = {
    'ORB-trend (intraday)':      (s_orb_trend, dict(k_tgt=[0.25, 0.35, 0.5, 0.75, 1.0], max_k=[3, 7, 13], filt=['sma', 'st', 'sma200'])),
    'Trap fade (intraday)':      (s_trap_fade, dict(k_tgt=[0.5, 0.75, 1.0, 1.5], max_k=[4, 7, 13], filt=['none', 'trend'])),
    'Gap fill (intraday)':       (s_gap_fill, dict(gap_pct=[0.3, 0.5, 0.8], fill=[0.3, 0.5, 0.75, 1.0], filt=['none', 'trend'])),
    'RSI(2) pullback (positional)': (s_rsi2, dict(thr=[5, 10, 15, 25], atr_stop=[1.5, 2.0, 3.0], max_days=[5, 10], exit_rule=['sma5', 'upclose'])),
    'N down days (positional)':  (s_down_days, dict(n_down=[2, 3, 4], atr_stop=[1.5, 2.0, 3.0], max_days=[5, 10], filt=['sma200', 'st'])),
    'Bollinger dip (positional)': (s_bb_revert, dict(pctb=[0.0, 0.1, 0.2], atr_stop=[1.5, 2.0, 3.0], max_days=[5, 10], filt=['sma200', 'none'])),
}


# ------------------------------------------------------------------ metrics
def metrics(tr):
    if not tr: return None
    p = np.array([(x[4] - x[3]) * x[2] - A.cost for x in tr])
    eq = p.cumsum(); dd = (np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max()
    w = p[p > 0]; l = p[p <= 0]
    streak = cur = 0
    for v in p:
        cur = cur + 1 if v <= 0 else 0; streak = max(streak, cur)
    return dict(n=len(p), win=len(w) / len(p) * 100, avg_w=w.mean() if len(w) else 0, avg_l=l.mean() if len(l) else 0,
                exp=p.mean(), total=p.sum(), pf=(w.sum() / -l.sum()) if l.sum() < 0 else np.inf,
                maxdd=dd, worst=p.min(), streak=streak,
                stops=sum(x[5] in ('stop', 'gap-stop') for x in tr) / len(p) * 100)


def fmt(mt):
    if not mt: return '| 0 | – | – | – | – | – | – | – | – | – |'
    return (f"| {mt['n']} | **{mt['win']:.0f}%** | {mt['avg_w']:+.0f} | {mt['avg_l']:+.0f} | {mt['exp']:+.1f} | "
            f"{mt['total']:+.0f} | {mt['pf']:.2f} | {mt['maxdd']:.0f} | {mt['worst']:+.0f} | {mt['streak']} |")


HDR = "| Trades | Win % | Avg win | Avg loss | Exp/trade | Total pts | PF | Max DD | Worst | Max losing streak |"
lines = [f"# Strategy lab results\n\nTrain {A.train_start}..{A.train_end} · Test {A.test_start}..{A.test_end} · cost {A.cost} pts/trade\n",
         f"Parameter choice (train only): highest expectancy among combos with win % >= {A.min_win} and >= 30 trades; "
         "if none reach that, highest win % among combos with positive expectancy.\n"]
summary = []
for name, (fn, grid) in STRATS.items():
    keys = list(grid); rows = []
    for vals in itertools.product(*grid.values()):
        kw = dict(zip(keys, vals)); mt = metrics(fn('train', **kw))
        if mt and mt['n'] >= 30: rows.append((kw, mt))
    hi = [r for r in rows if r[1]['win'] >= A.min_win and r[1]['exp'] > 0]
    pick = max(hi, key=lambda r: r[1]['exp']) if hi else max([r for r in rows if r[1]['exp'] > 0] or rows, key=lambda r: r[1]['win'])
    kw, mtr = pick
    test_tr = fn('test', **kw); mte = metrics(test_tr)
    pd.DataFrame(test_tr, columns=['entry_day', 'exit_day', 'side', 'entry', 'exit', 'reason']).assign(
        pnl=lambda x: (x.exit - x.entry) * x.side - A.cost).to_csv(
        os.path.join(A.out, name.split(' (')[0].replace(' ', '_').replace('(', '').replace(')', '') + '_test_trades.csv'), index=False)
    best_win = max(rows, key=lambda r: r[1]['win'])
    lines += [f"\n## {name}\n", f"{fn.__doc__.strip()}\n", f"Chosen params: `{kw}`\n",
              "| Period " + HDR, "|---" * 11 + "|",
              "| Train " + fmt(mtr), "| **Test (unseen)** " + fmt(mte),
              f"\nHighest win % seen in train grid: {best_win[1]['win']:.0f}% with `{best_win[0]}` "
              f"(exp {best_win[1]['exp']:+.1f} pts/trade, {best_win[1]['n']} trades)\n"]
    summary.append((name, kw, mtr, mte))
    print(f"{name:32s} train win {mtr['win']:5.1f}% exp {mtr['exp']:+6.1f} | test win {mte['win'] if mte else 0:5.1f}% "
          f"exp {mte['exp'] if mte else 0:+6.1f} n={mte['n'] if mte else 0} dd={mte['maxdd'] if mte else 0:.0f}  {kw}")

lines += ["\n## Summary (test period, unseen data)\n", "| Strategy " + HDR, "|---" * 11 + "|"]
for name, kw, mtr, mte in summary:
    lines.append(f"| {name} " + fmt(mte))
open(os.path.join(A.out, 'results.md'), 'w', encoding='utf-8').write("\n".join(lines))
print(f"\nWrote {A.out}")
