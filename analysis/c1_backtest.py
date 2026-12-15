"""Mechanical backtest of the 1st-candle (C1) breakout rules on NIFTY 15-min data.

Rules (from prompt.md):
  signal  = first candle #2..#25 that CLOSES above C1H (long) or below C1L (short)
  entry   = close of the signal candle
  stop    = a later candle CLOSES beyond the opposite C1 level -> exit at that close
  exit    = 3:30 close (#25) otherwise
  success = trade P&L > 0
Previous close / PDH / PDL come from the official daily file (nifty_daily_ohlc.csv) when it has the day.

Usage:
  python analysis/c1_backtest.py --start 2026-03-01 --end 2026-12-31
Writes backtest_rows.csv, stats.md, daylog.md into --out (default nifty_data/backtest/<start>_<end>).
"""
import argparse, csv, collections, os, statistics as st
from official_ohlc import DAILY, read_ohlc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--csv', default=os.path.join(ROOT, 'nifty_data', 'nifty_15m_ohlc.csv'))
ap.add_argument('--daily', default=DAILY, help='official daily OHLC file (previous close / PDH / PDL)')
ap.add_argument('--start', required=True, help='first day to test, YYYY-MM-DD')
ap.add_argument('--end', default='9999-12-31', help='last day to test, YYYY-MM-DD (default: latest)')
ap.add_argument('--out', help='output folder')
a = ap.parse_args()
OFF = read_ohlc(a.daily)
src, start, end = a.csv, a.start, a.end
outdir = a.out or os.path.join(ROOT, 'nifty_data', 'backtest', f"{start}_{end if end != '9999-12-31' else 'latest'}")
os.makedirs(outdir, exist_ok=True)
D = collections.OrderedDict()
for r in csv.DictReader(open(src)):
    D.setdefault(r['date'][:10], []).append(
        dict(t=r['date'][11:16], o=float(r['open']), h=float(r['high']), l=float(r['low']), c=float(r['close'])))
days = list(D)
rows, skipped = [], []
for i, day in enumerate(days):
    if day < start or day > end or i == 0:
        continue
    c, p = D[day], D[days[i - 1]]
    if len(c) < 25 or c[0]['t'] != '09:15':
        skipped.append((day, len(c)))
        continue
    pc = p[-1]['c']; pdh = max(x['h'] for x in p); pdl = min(x['l'] for x in p)
    if days[i - 1] in OFF: _, pdh, pdl, pc = OFF[days[i - 1]]      # official previous-day bar
    plch, plcl = p[-1]['h'], p[-1]['l']
    O, H, L, C = c[0]['o'], max(x['h'] for x in c), min(x['l'] for x in c), c[-1]['c']
    c1h, c1l = c[0]['h'], c[0]['l']
    gap = O - pc; gp = gap / pc * 100
    if O > pdh: gtype = 'Gap-up > PDH'
    elif O < pdl: gtype = 'Gap-down < PDL'
    elif gp > 0.2: gtype = 'Gap-up'
    elif gp < -0.2: gtype = 'Gap-down'
    else: gtype = 'Flat'
    lO, lH, lL, lC = OFF.get(day, (O, H, L, C))  # log columns: official day bar; C stays the tradeable 3:30 close
    rec = dict(date=day, O=lO, H=lH, L=lL, C=lC, pc=pc, gap=gap, gtype=gtype, c1h=c1h, c1l=c1l,
               c1r=c1h - c1l, pdh=pdh, pdl=pdl, plch=plch, plcl=plcl)
    sig = None
    for k in range(1, 25):
        if c[k]['c'] > c1h: sig = ('L', k); break
        if c[k]['c'] < c1l: sig = ('S', k); break
    # wick-only breaks before the signal (trap candles)
    lim = sig[1] if sig else 25
    rec['wick_up'] = any(c[j]['h'] > c1h for j in range(1, lim))
    rec['wick_dn'] = any(c[j]['l'] < c1l for j in range(1, lim))
    if not sig:
        rec.update(dir='-', k=None, entry=None, exitp=None, exitk=None, pnl=0, mfe=0, mae=0,
                   stopped=False, result='NO SIGNAL', reason='Inside day: no close beyond C1H/C1L',
                   held=None, sar=0, conf=None, fake=False, nxt=None)
        rows.append(rec); continue
    d, k = sig
    s = 1 if d == 'L' else -1
    entry = c[k]['c']
    stop_lvl = c1l if d == 'L' else c1h
    exitk, exitp, stopped = 24, C, False
    for j in range(k + 1, 25):
        if (d == 'L' and c[j]['c'] < stop_lvl) or (d == 'S' and c[j]['c'] > stop_lvl):
            exitk, exitp, stopped = j, c[j]['c'], True; break
    seg = c[k + 1:exitk + 1] or [c[k]]
    mfe = max((x['h'] - entry) if d == 'L' else (entry - x['l']) for x in seg)
    mae = max((entry - x['l']) if d == 'L' else (x['h'] - entry) for x in seg)
    pnl = (exitp - entry) * s
    # stop-and-reverse: if stopped, take the opposite trade to EOD
    sar = pnl + ((C - exitp) * -s if stopped else 0)
    # did price break PDH/PDL in signal direction after entry (confirmation)?
    conf = None
    for j in range(k, 25):
        if (d == 'L' and c[j]['c'] > pdh) or (d == 'S' and c[j]['c'] < pdl):
            conf = j + 1; break
    # fakeout = next candle closes back inside the C1 range
    fake = k + 1 < 25 and c1l <= c[k + 1]['c'] <= c1h
    held = (C > c1h) if d == 'L' else (C < c1l)  # day closed beyond the signal level
    if pnl > 0:
        res, reason = 'SUCCESS', ''
    elif stopped:
        res, reason = 'FAIL', 'Whipsaw: reversed and closed beyond opposite C1 level'
    else:
        res, reason = 'FAIL', 'Faded: no reversal, but closed back past entry by 3:30'
    nxt = None
    if i + 1 < len(days) and len(D[days[i + 1]]) >= 25:
        nxt = (D[days[i + 1]][-1]['c'] - C) * s > 0
    rec.update(dir=d, k=k + 1, entry=entry, exitp=exitp, exitk=exitk + 1, pnl=pnl, mfe=mfe, mae=mae,
               stopped=stopped, result=res, reason=reason, held=held, sar=sar, conf=conf, fake=fake, nxt=nxt)
    rows.append(rec)

# ---------- write per-day CSV ----------
keys = list(rows[0].keys())
with open(f'{outdir}/backtest_rows.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)

# ---------- aggregate ----------
T = [r for r in rows if r['dir'] != '-']
def stats(sub):
    n = len(sub)
    if not n: return (0, '-', '-', '-', '-')
    win = sum(r['pnl'] > 0 for r in sub)
    return (n, f"{win}/{n}", f"{win / n * 100:.0f}%", f"{sum(r['pnl'] for r in sub) / n:+.0f}",
            f"{sum(r['pnl'] for r in sub):+.0f}")
def table(title, groups):
    out = [f"\n#### {title}\n", "| Bucket | Trades | Wins | Win % | Avg P&L (pts) | Total P&L (pts) |", "|---|---|---|---|---|---|"]
    for name, sub in groups:
        n, w, pct, avg, tot = stats(sub)
        out.append(f"| {name} | {n} | {w} | {pct} | {avg} | {tot} |")
    return "\n".join(out)

md = []
n_days = len(rows); n_ns = n_days - len(T)
wins = [r for r in T if r['pnl'] > 0]; fails = [r for r in T if r['pnl'] <= 0]
md.append(f"PERIOD {rows[0]['date']} .. {rows[-1]['date']}  days={n_days} trades={len(T)} nosignal={n_ns} skipped={skipped}")
md.append(f"WIN {len(wins)}  FAIL {len(fails)}  win%={len(wins)/len(T)*100:.1f}")
avg = lambda xs: st.mean(xs) if xs else 0
md.append(f"avg win {avg([r['pnl'] for r in wins]):.1f}  avg loss {avg([r['pnl'] for r in fails]):.1f}  total {sum(r['pnl'] for r in T):.0f}")
md.append(f"held (day close beyond signal level) {sum(r['held'] for r in T)}/{len(T)}")
md.append(f"stopped {sum(r['stopped'] for r in T)}  faded {sum((not r['stopped']) and r['pnl']<=0 for r in T)}")
md.append(f"SAR total {sum(r['sar'] for r in T):.0f}  SAR wins {sum(r['sar']>0 for r in T)}")
for th in (30, 50, 100):
    md.append(f"MFE>={th}: {sum(r['mfe']>=th for r in T)}/{len(T)}   fails with MFE>={th}: {sum(r['mfe']>=th for r in fails)}/{len(fails)}")
md.append(f"next-day follow-through {sum(bool(r['nxt']) for r in T if r['nxt'] is not None)}/{sum(r['nxt'] is not None for r in T)}")
md.append(f"median C1 range {st.median(r['c1r'] for r in rows):.0f}")

def k_bucket(r):
    return '#2–#3' if r['k'] <= 3 else '#4–#6' if r['k'] <= 6 else '#7–#12' if r['k'] <= 12 else '#13–#25'
md.append(table("By signal candle (timing)", [(b, [r for r in T if k_bucket(r) == b]) for b in ['#2–#3', '#4–#6', '#7–#12', '#13–#25']]))
md.append(table("By direction", [('Long ⬆️', [r for r in T if r['dir'] == 'L']), ('Short ⬇️', [r for r in T if r['dir'] == 'S'])]))
md.append(table("By open type", [(g, [r for r in T if r['gtype'] == g]) for g in ['Gap-up > PDH', 'Gap-up', 'Flat', 'Gap-down', 'Gap-down < PDL']]))
def withgap(r):
    if r['gap'] > 0.002 * r['pc']: return 'With gap' if r['dir'] == 'L' else 'Against gap (gap fill)'
    if r['gap'] < -0.002 * r['pc']: return 'With gap' if r['dir'] == 'S' else 'Against gap (gap fill)'
    return 'Flat open'
md.append(table("Signal vs gap direction", [(g, [r for r in T if withgap(r) == g]) for g in ['With gap', 'Against gap (gap fill)', 'Flat open']]))
q = sorted(r['c1r'] for r in rows); t1, t2 = q[len(q) // 3], q[2 * len(q) // 3]
md.append(table(f"By 1st-candle range (terciles: <{t1:.0f}, {t1:.0f}–{t2:.0f}, >{t2:.0f} pts)",
                [(f'Narrow (<{t1:.0f})', [r for r in T if r['c1r'] < t1]), (f'Medium', [r for r in T if t1 <= r['c1r'] <= t2]), (f'Wide (>{t2:.0f})', [r for r in T if r['c1r'] > t2])]))
md.append(table("Wick-only break on the OTHER side before the signal (trap seen first)",
                [('Yes – trap on opposite side first', [r for r in T if (r['dir'] == 'L' and r['wick_dn']) or (r['dir'] == 'S' and r['wick_up'])]),
                 ('No', [r for r in T if not ((r['dir'] == 'L' and r['wick_dn']) or (r['dir'] == 'S' and r['wick_up']))])]))
md.append(table("Next candle after signal", [('Closes back inside C1 (fakeout)', [r for r in T if r['fake']]), ('Stays outside C1', [r for r in T if not r['fake']])]))
md.append(table("PDH/PDL broken later the same day (confirmation)", [('Confirmed', [r for r in T if r['conf']]), ('Not confirmed', [r for r in T if not r['conf']])]))
md.append(table("Signal already beyond PDH/PDL at entry",
                [('Entry beyond PDH/PDL', [r for r in T if (r['dir'] == 'L' and r['entry'] > r['pdh']) or (r['dir'] == 'S' and r['entry'] < r['pdl'])]),
                 ('Entry inside prev-day range', [r for r in T if not ((r['dir'] == 'L' and r['entry'] > r['pdh']) or (r['dir'] == 'S' and r['entry'] < r['pdl']))])]))
yr = collections.OrderedDict()
for r in T: yr.setdefault(r['date'][:4], []).append(r)
md.append(table("By year", list(yr.items())))
mon = collections.OrderedDict()
for r in T: mon.setdefault(r['date'][:7], []).append(r)
md.append(table("By month", list(mon.items())))
open(f'{outdir}/stats.md', 'w', encoding='utf-8').write("\n".join(md))

# ---------- per-day markdown log ----------
def f(x): return '' if x is None else f"{x:.2f}"
lines = ["| Date | Open | High | Low | Close | Open type | C1H | C1L | Signal | Entry | Exit | P&L | MFE | Result | Why / notes |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for r in reversed(rows):
    if r['dir'] == '-':
        lines.append(f"| {r['date']} | {f(r['O'])} | {f(r['H'])} | {f(r['L'])} | {f(r['C'])} | {r['gtype']} | {f(r['c1h'])} | {f(r['c1l'])} | — | | | 0 | | ⚪ NO SIGNAL | Inside day |")
        continue
    arrow = '⬆️ L' if r['dir'] == 'L' else '⬇️ S'
    notes = []
    if r['stopped']: notes.append(f"stopped #{r['exitk']}")
    if r['fake']: notes.append('next candle back inside')
    if r['conf']: notes.append(f"{'PDH' if r['dir']=='L' else 'PDL'} broken #{r['conf']}")
    if (r['dir'] == 'L' and r['wick_dn']) or (r['dir'] == 'S' and r['wick_up']): notes.append('opposite wick trap first')
    if r['pnl'] <= 0 and not r['stopped']: notes.append('faded by close')
    res = '✅' if r['pnl'] > 0 else '❌'
    lines.append(f"| {r['date']} | {f(r['O'])} | {f(r['H'])} | {f(r['L'])} | {f(r['C'])} | {r['gtype']} | {f(r['c1h'])} | {f(r['c1l'])} | {arrow} #{r['k']} | {f(r['entry'])} | {f(r['exitp'])} | {r['pnl']:+.0f} | {r['mfe']:.0f} | {res} | {'; '.join(notes)} |")
open(f'{outdir}/daylog.md', 'w', encoding='utf-8').write("\n".join(lines))
print("\n".join(md))
print(f"\nWrote {outdir}")
