"""Compare tradeable variants of the 1st-candle (C1) breakout rule.

Every variant decides its entry using only candles that have already closed (no hindsight).
Stop = a 15-min close back beyond the opposite C1 level; otherwise exit at the 3:30 close,
unless the variant sets a profit target / breakeven stop.

Usage:
  python analysis/c1_variants.py --start 2026-03-01 --end 2026-12-31
"""
import argparse, csv, collections, os
from official_ohlc import DAILY, read_ohlc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--csv', default=os.path.join(ROOT, 'nifty_data', 'nifty_15m_ohlc.csv'))
ap.add_argument('--start', required=True, help='first day to test, YYYY-MM-DD')
ap.add_argument('--end', default='9999-12-31', help='last day to test, YYYY-MM-DD (default: latest)')
ap.add_argument('--daily', default=DAILY, help='official daily OHLC file (previous close / PDH / PDL)')
a = ap.parse_args()
OFF = read_ohlc(a.daily)

D = collections.OrderedDict()
for r in csv.DictReader(open(a.csv)):
    D.setdefault(r['date'][:10], []).append(
        dict(o=float(r['open']), h=float(r['high']), l=float(r['low']), c=float(r['close'])))
days = list(D)


def contexts():
    for i, day in enumerate(days):
        if day < a.start or day > a.end or i == 0 or len(D[day]) < 25:
            continue
        c, p = D[day], D[days[i - 1]]
        pdh, pdl, pc = max(x['h'] for x in p), min(x['l'] for x in p), p[-1]['c']
        if days[i - 1] in OFF: _, pdh, pdl, pc = OFF[days[i - 1]]   # official previous-day bar
        yield dict(c=c, c1h=c[0]['h'], c1l=c[0]['l'], pdh=pdh, pdl=pdl, pc=pc)


def first_sig(x):
    for k in range(1, 25):
        if x['c'][k]['c'] > x['c1h']: return ('L', k)
        if x['c'][k]['c'] < x['c1l']: return ('S', k)


# ---------- entry filters ----------
def base(x): return first_sig(x)

def early_only(x):
    s = first_sig(x); return s if s and s[1] <= 2 else None

def with_gap(x):
    s = first_sig(x)
    if not s: return None
    g = x['c'][0]['o'] - x['pc']
    if s[0] == 'L' and g < -0.002 * x['pc']: return None
    if s[0] == 'S' and g > 0.002 * x['pc']: return None
    return s

def two_candle(x):
    """Enter on the candle AFTER the signal, only if it also closes outside C1 the same way."""
    s = first_sig(x)
    if not s or s[1] + 1 > 24: return None
    d, k = s; nc = x['c'][k + 1]['c']
    if (d == 'L' and nc > x['c1h']) or (d == 'S' and nc < x['c1l']): return (d, k + 1)

def pd_break(x):
    """After the C1 signal, enter only when a candle closes beyond PDH (long) / PDL (short)."""
    s = first_sig(x)
    if not s: return None
    d, k = s
    for j in range(k, 25):
        cj = x['c'][j]['c']
        if d == 'L' and cj < x['c1l']: return None
        if d == 'S' and cj > x['c1h']: return None
        if (d == 'L' and cj > x['pdh']) or (d == 'S' and cj < x['pdl']): return (d, j) if j < 24 else None

def combo(x):
    s = two_candle(x)
    return s if s and with_gap(x) else None


# ---------- simulator ----------
def run(name, entry_fn, target=None, be=None, sar=False):
    res = []
    for x in contexts():
        e = entry_fn(x)
        if not e: continue
        c = x['c']; d, k = e; entry = c[k]['c']; sg = 1 if d == 'L' else -1
        stop = x['c1l'] if d == 'L' else x['c1h']
        tg = target(x) if target else None
        out, armed, stop_px = (c[24]['c'] - entry) * sg, False, None
        for j in range(k + 1, 25):
            fav = (c[j]['h'] - entry) if d == 'L' else (entry - c[j]['l'])
            if tg and fav >= tg: out = tg; break
            cl = (c[j]['c'] - entry) * sg
            if (d == 'L' and c[j]['c'] < stop) or (d == 'S' and c[j]['c'] > stop):
                out, stop_px = cl, c[j]['c']; break
            if armed and cl <= 0: out = cl; break
            if be and fav >= be: armed = True
        if sar and stop_px is not None:
            out += (c[24]['c'] - stop_px) * -sg
        res.append(out)
    n = len(res)
    if not n:
        print(f"| {name} | 0 | - | - | - | - |"); return
    w = sum(r > 0 for r in res)
    print(f"| {name} | {n} | {w}/{n} | {w / n * 100:.0f}% | {sum(res) / n:+.0f} | {sum(res):+.0f} |")


print(f"Period {a.start} .. {a.end}\n")
print("| Variant | Trades | Wins | Win % | Avg P&L | Total P&L |\n|---|---|---|---|---|---|")
run("A. Base rule (first close beyond C1)", base)
run("B. Only signals at #2-#3", early_only)
run("C. Skip signals against the gap", with_gap)
run("D. 2-candle confirmation", two_candle)
run("E. Enter only on close beyond PDH/PDL after C1 signal", pd_break)
run("F. C + D combined", combo)
run("G. Target = 1 x C1 range", base, target=lambda x: x['c1h'] - x['c1l'])
run("H. Fixed target 50 pts", base, target=lambda x: 50)
run("I. Fixed target 75 pts", base, target=lambda x: 75)
run("J. Breakeven stop once +50 in favour", base, be=50)
run("K. Target 100 + breakeven after +50", base, target=lambda x: 100, be=50)
run("L. Stop-and-reverse once when stopped", base, sar=True)
