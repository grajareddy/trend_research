"""Robustness scan for the INTRADAY strategies in strategy_lab.py (train vs test, every grid combo).

Usage
  python analysis/intraday_explore.py --min-win 75
"""
import argparse, itertools, os, sys
import pandas as pd

_argv = sys.argv; sys.argv = [sys.argv[0]]
ap = argparse.ArgumentParser(); ap.add_argument('--min-win', type=float, default=75.0)
ARGS = ap.parse_args(_argv[1:])
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'strategy_lab.py'), encoding='utf-8').read().split('# ------------------------------------------------------------------ metrics')[0]
exec(src)
src2 = open(os.path.join(here, 'strategy_lab.py'), encoding='utf-8').read()
exec(src2[src2.index('def metrics'):src2.index('def fmt')])

GRIDS = {
    'ORB-trend': (s_orb_trend, dict(k_tgt=[0.15, 0.25, 0.35, 0.5, 0.75, 1.0], max_k=[2, 3, 7, 13], filt=['sma', 'st', 'sma200'])),
    'Trap fade': (s_trap_fade, dict(k_tgt=[0.25, 0.5, 0.75, 1.0], max_k=[4, 7, 13], filt=['none', 'trend'])),
    'Gap fill':  (s_gap_fill, dict(gap_pct=[0.3, 0.5, 0.8], fill=[0.2, 0.3, 0.5, 0.75], filt=['none', 'trend'])),
}
rows = []
for name, (fn, grid) in GRIDS.items():
    for vals in itertools.product(*grid.values()):
        kw = dict(zip(grid, vals)); a, b = metrics(fn('train', **kw)), metrics(fn('test', **kw))
        if a and b and a['n'] >= 30 and b['n'] >= 15:
            rows.append(dict(strategy=name, params=str(kw), tr_n=a['n'], tr_win=a['win'], tr_exp=a['exp'],
                             te_n=b['n'], te_win=b['win'], te_exp=b['exp'], te_dd=b['maxdd'], te_avg_l=b['avg_l']))
df = pd.DataFrame(rows); df.to_csv(os.path.join(A.out, 'intraday_scan.csv'), index=False)
df['min_win'] = df[['tr_win', 'te_win']].min(axis=1)
pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 60)
print("Highest win % in BOTH periods (any expectancy):")
print(df.sort_values('min_win', ascending=False).head(10).round(1).to_string(index=False))
print("\nPositive expectancy in BOTH periods:")
print(df[(df.tr_exp > 0) & (df.te_exp > 0)].sort_values('min_win', ascending=False).head(10).round(1).to_string(index=False))
