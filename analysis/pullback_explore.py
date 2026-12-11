"""Robustness scan for POSITIONAL long-only pullback strategies (reuses strategy_lab data + simulator).

For every entry/exit/stop combo it reports TRAIN and TEST separately, and keeps only combos that
are good in BOTH periods (so the result is not a lucky fit to one period).

Usage
  python analysis/pullback_explore.py --min-win 75
"""
import itertools, os, sys
import numpy as np, pandas as pd

sys.argv, _argv = [sys.argv[0]], sys.argv      # let strategy_lab parse its own defaults
import argparse
ap = argparse.ArgumentParser(); ap.add_argument('--min-win', type=float, default=75.0)
ap.add_argument('--cost', type=float, default=0.0)
ARGS = ap.parse_args(_argv[1:])

here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'strategy_lab.py'), encoding='utf-8').read().split('# ------------------------------------------------------------------ strategies')[0]
exec(src)                                       # loads DAYS, dl, daily, positional(), period()
A.cost = ARGS.cost

ENTRY = {
    'rsi2<5':    lambda r: r.rsi2 < 5,
    'rsi2<10':   lambda r: r.rsi2 < 10,
    'rsi2<20':   lambda r: r.rsi2 < 20,
    'pctb<0':    lambda r: r.pctb < 0,
    'pctb<0.1':  lambda r: r.pctb < 0.1,
    '3 down':    lambda r: r.downs >= 3,
    'rsi3<15':   lambda r: r.rsi3 < 15,
}
TREND = {
    'close>sma200': lambda r: r.close > r.sma200,
    'sma50>sma200': lambda r: r.sma50 > r.sma200,
    'any':          lambda r: True,
}
EXIT = {
    'upclose':  lambda j, e=None: daily.close.iloc[j] > daily.close.iloc[j - 1],
    'sma5':     lambda j, e=None: daily.close.iloc[j] > daily.sma5.iloc[j],
    'prevhigh': lambda j, e=None: daily.close.iloc[j] > daily.high.iloc[j - 1],
    'rsi2>70':  lambda j, e=None: daily.rsi2.iloc[j] > 70,
    'profit':   lambda j, e: daily.close.iloc[j] > e,
    'profit+':  lambda j, e: daily.close.iloc[j] > e + 0.25 * daily.atr14.iloc[j],
}
STOPS = [2.0, 3.0, 4.0]
MAXD = [5, 10]


def run(which, ent, trd, ext, st, md):
    out = []; i = 200
    while i < len(dl) - 1:
        r = daily.iloc[i]
        if period(dl[i], which) and TREND[trd](r) and ENTRY[ent](r):
            xd, px, why, xi = positional(i + 1, 1, st * r.atr14, EXIT[ext], md)
            out.append((dl[i + 1], xd, 1, DAYS[dl[i + 1]][0, 0], px, why)); i = xi
        i += 1
    return out


def mt(tr):
    if len(tr) < 10: return None
    p = np.array([(x[4] - x[3]) - A.cost for x in tr]); eq = p.cumsum()
    return dict(n=len(p), win=(p > 0).mean() * 100, exp=p.mean(), dd=(np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max(),
                worst=p.min(), stops=np.mean([x[5] in ('stop', 'gap-stop') for x in tr]) * 100,
                days=np.mean([dl.index(x[1]) - dl.index(x[0]) for x in tr]))


res = []
for ent, trd, ext, st, md in itertools.product(ENTRY, TREND, EXIT, STOPS, MAXD):
    a, b = mt(run('train', ent, trd, ext, st, md)), mt(run('test', ent, trd, ext, st, md))
    if a and b: res.append(((ent, trd, ext, st, md), a, b))
df = pd.DataFrame([dict(entry=k[0], trend=k[1], exit=k[2], atr_stop=k[3], max_days=k[4],
                        tr_n=a['n'], tr_win=a['win'], tr_exp=a['exp'], tr_dd=a['dd'],
                        te_n=b['n'], te_win=b['win'], te_exp=b['exp'], te_dd=b['dd'], te_worst=b['worst'],
                        te_stops=b['stops'], te_days=b['days']) for k, a, b in res])
df.to_csv(os.path.join(A.out, 'pullback_scan.csv'), index=False)
good = df[(df.tr_win >= ARGS.min_win) & (df.te_win >= ARGS.min_win) & (df.tr_exp > 0) & (df.te_exp > 0)]
good = good.assign(min_win=good[['tr_win', 'te_win']].min(axis=1)).sort_values(['min_win', 'te_exp'], ascending=False)
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30)
print(f"{len(df)} combos scanned, {len(good)} robust (win >= {ARGS.min_win}% and exp > 0 in BOTH train and test)\n")
print(good.head(30).round(1).to_string(index=False))
