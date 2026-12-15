"""Next-day trade plan for NIFTY.

Data: official daily / weekly / monthly OHLC (nifty_daily_ohlc.csv, nifty_weekly_ohlc.csv,
nifty_monthly_ohlc.csv) for the previous-day levels, indicators and support / resistance, and the
15-min file (nifty_15m_ohlc.csv) for the candles. If the 15-min file already holds part of the next
session, the plan uses its 1st candle and checks the candles after it.

What each strategy needs, and when you can act:
  P1 / P2 (positional) : decided at the PREVIOUS day's close -> buy at the 9:15 OPEN. Nothing else needed.
  I1 GAP-FADE          : needs today's OPEN (gap size) + the 1st candle CLOSE (did it turn against the gap?)
                         -> entry at 9:30.
  C1 BREAKOUT          : needs the 1st candle HIGH / LOW -> entry when a later candle CLOSES beyond them
                         (best at #2-#3, with the next candle also closing outside). Rules: prompt.md section 3.

Support / resistance: horizontal levels where at least 2 references meet within 0.25% (monthly, weekly,
daily and 15-min swing highs/lows, previous day / week / month high-low-close, round numbers, SMAs).
Score = reference weights (monthly 3, weekly 2, daily 1, 15-min 0.5, PDH/PDL 2, ...) + 0.15 per daily
bar (last 250) and 0.3 per weekly bar (last 104) whose high or low turned in the zone.

Usage
  python analysis/next_day_plan.py                         # plan + levels (uses today's candles if present)
  python analysis/next_day_plan.py --c1 26010 26050 25980 25995
        # pass the 1st candle open high low close yourself (overrides the CSV)
  python analysis/next_day_plan.py --asof 2026-12-10       # replay the plan as of an earlier day
"""
import argparse
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from official_ohlc import DAILY, MONTHLY, WEEKLY, read_ohlc, read_periods  # noqa: E402
from strategies import ROOT, load, p1_signal, p2_signal, run_positional, exit_profit, exit_profit_plus  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--csv', default=os.path.join(ROOT, 'nifty_data', 'nifty_15m_ohlc.csv'))
ap.add_argument('--daily', default=DAILY)
ap.add_argument('--weekly', default=WEEKLY)
ap.add_argument('--monthly', default=MONTHLY)
ap.add_argument('--asof', help='use data up to and including this day (default: latest)')
ap.add_argument('--c1', nargs=4, type=float, metavar=('OPEN', 'HIGH', 'LOW', 'CLOSE'),
                help='1st candle (9:15-9:30) of the NEXT day, once it has closed')
a = ap.parse_args()

days, dl, dy = load(a.csv, a.daily)
if a.asof:
    dl = [d for d in dl if d <= a.asof]; dy = dy.loc[dl]
last = dl[-1]; r = dy.iloc[-1]; cd = days[last]
pc, pdh, pdl = r.close, r.high, r.low
plch, plcl = cd[24, 1], cd[24, 2]

# load() keeps only full sessions; a partial session right after `last` is today's live data
raw = pd.read_csv(a.csv); raw['day'] = raw['date'].str[:10]
nxt = sorted(d for d in raw['day'].unique() if d > last)
today = raw[raw.day == nxt[0]] if nxt else None
if today is not None and not (0 < len(today) < 25):
    today = None
tc = today[['open', 'high', 'low', 'close']].to_numpy() if today is not None else None
tt = today['date'].str[11:16].tolist() if today is not None else []
c1_src = '--c1'
if tc is not None and not a.c1:
    a.c1 = list(tc[0]); c1_src = f"CSV, {nxt[0]}, {len(tc)} candle(s) so far, last {tt[-1]}"
session = nxt[0] if nxt else (pd.Timestamp(last) + pd.offsets.BDay(1)).strftime('%Y-%m-%d')

# weekly / monthly bars as known at the close of `last` (the period in progress is rebuilt from daily bars)
OFFD = read_ohlc(a.daily)


def asof_periods(rows):
    rows = [dict(x) for x in rows if x['date'] <= last]
    if rows and rows[-1]['end'] > last:
        x = rows[-1]; ds = [d for d in sorted(OFFD) if x['date'] <= d <= last]
        x.update(end=ds[-1], days=len(ds), high=max(OFFD[d][1] for d in ds), low=min(OFFD[d][2] for d in ds),
                 close=OFFD[ds[-1]][3])
    return rows


wk, mo = asof_periods(read_periods(a.weekly)), asof_periods(read_periods(a.monthly))
same_wk = bool(wk) and pd.Timestamp(wk[-1]['date']).to_period('W-SUN') == pd.Timestamp(session).to_period('W-SUN')
same_mo = bool(mo) and mo[-1]['date'][:7] == session[:7]
pw = wk[-2] if same_wk and len(wk) > 1 else wk[-1] if wk else None     # previous COMPLETE week / month
pm = mo[-2] if same_mo and len(mo) > 1 else mo[-1] if mo else None
cw = wk[-1] if same_wk else None                                       # week / month in progress (so far)
cm = mo[-1] if same_mo else None

TOL = pc * 0.0025            # S/R zone width: references within 0.25% (~65 pts at 26000) form one level
NEAR = pc * 0.0015           # RESIST. / SUPPORT rule: C1 level "near" PDH / PDL / a round number = within 0.15%
ROUND = 500                  # round-number step (25000, 25500, 26000 ...)


def line(t=''): print(t)


def near_round(p):
    k = round(p / ROUND) * ROUND
    return k if abs(p - k) <= NEAR else None


def sma(xs, n): return sum(xs[-n:]) / n if len(xs) >= n else None


# ---------------- support / resistance
def sr_levels(ref, live_c1=None):
    span = max(3 * r.atr14, 0.03 * ref)
    cand = []

    def add(p, w, lab):
        if p is not None and abs(p - ref) <= span: cand.append((p, w, lab))

    def swings(bars, n, w, tag):           # fractal pivots: highest high / lowest low of 2n+1 bars
        for i in range(n, len(bars) - n):
            k, h, l = bars[i]
            if h == max(b[1] for b in bars[i - n:i + n + 1]): add(h, w, f"{tag} swing high {k}")
            if l == min(b[2] for b in bars[i - n:i + n + 1]): add(l, w, f"{tag} swing low {k}")

    swings([(x['date'][:7], x['high'], x['low']) for x in mo[-61:]], 2, 3, 'M')
    swings([(x['date'][2:], x['high'], x['low']) for x in wk[-105:]], 2, 2, 'W')
    swings([(d[2:], dy.high[d], dy.low[d]) for d in dl[-121:]], 3, 1, 'D')
    swings([(f"{d[5:]} #{j + 1}", days[d][j, 1], days[d][j, 2]) for d in dl[-5:] for j in range(25)], 4, 0.5, '15m')
    add(pdh, 2, 'PDH'); add(pdl, 2, 'PDL'); add(pc, 1.5, 'prev close'); add(plch, 1, 'PLC-H'); add(plcl, 1, 'PLC-L')
    if pw: add(pw['high'], 2, 'prev-week high'); add(pw['low'], 2, 'prev-week low'); add(pw['close'], 1, 'prev-week close')
    if pm: add(pm['high'], 3, 'prev-month high'); add(pm['low'], 3, 'prev-month low'); add(pm['close'], 1.5, 'prev-month close')
    for k in range(int((ref - span) // ROUND + 1) * ROUND, int(ref + span) + 1, ROUND):
        add(k, 1.5 if k % 1000 == 0 else 1, f"round {k}")
    for n in (20, 50, 200): add(getattr(r, f'sma{n}'), 1, f"SMA{n}")
    add(sma([x['close'] for x in wk], 20), 1.5, 'weekly SMA20')
    if live_c1: add(live_c1[0], 1.5, 'today C1H'); add(live_c1[1], 1.5, 'today C1L')

    cand.sort()
    groups = []
    for p in cand:
        if groups and p[0] - groups[-1][0][0] <= TOL: groups[-1].append(p)
        else: groups.append([p])
    dh = [(dy.high[d], dy.low[d]) for d in dl[-250:]]
    wh = [(x['high'], x['low']) for x in wk[-104:]]
    out = []
    for g in groups:
        if len({x[2] for x in g}) < 2: continue          # a level needs at least 2 references meeting there
        w = sum(x[1] for x in g); lvl = sum(x[0] * x[1] for x in g) / w
        td = sum(abs(h - lvl) <= TOL or abs(l - lvl) <= TOL for h, l in dh)
        tw = sum(abs(h - lvl) <= TOL or abs(l - lvl) <= TOL for h, l in wh)
        labs = [x[2] for x in sorted(g, key=lambda x: -x[1])]
        out.append(dict(lvl=lvl, lo=g[0][0], hi=g[-1][0], score=w + 0.15 * td + 0.3 * tw, td=td, tw=tw,
                        n=len(g), labs=list(dict.fromkeys(labs))))
    res = sorted(sorted([x for x in out if x['lvl'] > ref], key=lambda x: -x['score'])[:5], key=lambda x: x['lvl'])
    sup = sorted(sorted([x for x in out if x['lvl'] < ref], key=lambda x: -x['score'])[:5], key=lambda x: -x['lvl'])
    return res, sup


def fmt_lvl(tag, x, top):
    labs = ', '.join(x['labs'][:5]) + (f" +{len(x['labs']) - 5} more" if len(x['labs']) > 5 else '')
    zone = f"{x['lo']:.0f}-{x['hi']:.0f}" if x['hi'] - x['lo'] >= 1 else f"{x['lo']:.0f}"
    return (f"  {tag} {x['lvl']:8.0f}  zone {zone:<11} score {x['score']:4.1f}{' ★' if x['score'] == top else '  '}"
            f" | {x['n']} refs, turned here {x['td']}x daily / {x['tw']}x weekly | {labs}")


# ---------------- header
line(f"=== NIFTY plan for the next session ({session}) after {last} ===\n")
line("Previous-day levels (official daily bar)")
line(f"  Close {pc:.2f} | High (PDH) {pdh:.2f} | Low (PDL) {pdl:.2f} | last candle (PLC) H {plch:.2f} / L {plcl:.2f}")
line(f"  SMA20 {r.sma20:.0f} | SMA50 {r.sma50:.0f} | SMA200 {r.sma200:.0f} | ATR14 {r.atr14:.0f} | RSI3 {r.rsi3:.1f} | BB %b {r.pctb:.2f}")
trend = 'UP' if pc > r.sma50 else 'DOWN'
line(f"  Trend: close {'>' if pc > r.sma200 else '<'} SMA200, {'>' if pc > r.sma50 else '<'} SMA50 -> intraday bias {trend}")
if pw:
    ws = sma([x['close'] for x in wk], 20)
    line(f"  Weekly : prev week {pw['date']}..{pw['end']} H {pw['high']:.2f} L {pw['low']:.2f} C {pw['close']:.2f}"
         + (f" | this week so far H {cw['high']:.2f} L {cw['low']:.2f}" if cw else '')
         + (f" | close {'>' if pc > ws else '<'} 20-wk SMA {ws:.0f} -> weekly trend {'UP' if pc > ws else 'DOWN'}" if ws else ''))
if pm:
    ms = sma([x['close'] for x in mo], 10)
    line(f"  Monthly: prev month {pm['date'][:7]} H {pm['high']:.2f} L {pm['low']:.2f} C {pm['close']:.2f}"
         + (f" | this month so far H {cm['high']:.2f} L {cm['low']:.2f}" if cm else '')
         + (f" | close {'>' if pc > ms else '<'} 10-mo SMA {ms:.0f} -> monthly trend {'UP' if pc > ms else 'DOWN'}" if ms else ''))
if not (pw and pm):
    line("  (weekly / monthly files missing: run export_nifty_analysis.py)")

# ---------------- support / resistance
ref = tc[-1, 3] if tc is not None else pc
RES, SUP = sr_levels(ref, (tc[0, 1], tc[0, 2]) if tc is not None else None)
top = max([x['score'] for x in RES + SUP] or [0])
line(f"\n[0] SUPPORT / RESISTANCE around {ref:.2f} ({'latest 15-min close' if tc is not None else 'previous close'})"
     f"  (zone = refs within {TOL:.0f} pts; ★ = strongest)")
for i, x in enumerate(reversed(RES)): line(fmt_lvl(f"R{len(RES) - i}", x, top))
line(f"  -- {ref:.2f} --")
for i, x in enumerate(SUP): line(fmt_lvl(f"S{i + 1}", x, top))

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
line("  Long  : a 15-min candle CLOSES above C1H (best at #2-#3, next candle also closes above) | stop: close below C1L")
line("  Short : a 15-min candle CLOSES below C1L (best at #2-#3, next candle also closes below) | stop: close above C1H")
line(f"  CONFIRM : a later candle CLOSES above PLC-H {plch:.2f} / PDH {pdh:.2f} (long) or below PLC-L {plcl:.2f} / PDL {pdl:.2f} (short)")
line(f"  RESIST. : C1H (or #2 high) near PDH {pdh:.0f} or a round number (step {ROUND}) -> short-side resistance")
line(f"  SUPPORT : C1L (or #2 low) near PDL {pdl:.0f} or a round number -> long-side support")
line("  TRAP    : only a WICK past C1H/C1L, close back inside -> ignore / fade it")
line("  RANGE   : both C1H and C1L get a close beyond them -> book profits quickly")
line("  Avoid: signal only at #4-#6, a wick trap on the other side first, or trading against the gap")

if a.c1:
    o, h, l, c = a.c1
    gap = (o - pc) / pc * 100
    line(f"\n=== With 1st candle O {o} H {h} L {l} C {c}  (gap {gap:+.2f}%, range {h - l:.0f} pts) [{c1_src}] ===")
    i1 = None
    if gap >= 0.5 and c < o and trend == 'DOWN':
        i1 = (-1, c, h, c - 0.2 * (c - pc))
        line(f"  I1 ✅ SHORT at {c:.2f} | stop {h:.2f} | target {i1[3]:.2f}")
    elif gap <= -0.5 and c > o and trend == 'UP':
        i1 = (1, c, l, c + 0.2 * (pc - c))
        line(f"  I1 ✅ LONG at {c:.2f} | stop {l:.2f} | target {i1[3]:.2f}")
    else:
        if abs(gap) < 0.5:
            why = f"gap {gap:+.2f}% is under 0.5%"
        elif (gap > 0) != (trend == 'DOWN'):
            why = (f"gap-{'UP' if gap > 0 else 'DOWN'} would need a {'SHORT' if gap > 0 else 'LONG'} fade, "
                   f"but the trend is {trend}")
        else:
            why = (f"1st candle closed {'GREEN' if c > o else 'RED' if c < o else 'flat'}, "
                   f"needs {'RED' if gap > 0 else 'GREEN'} to turn against the gap")
        line(f"  I1: no trade ({why})")
    if i1 and tc is not None and len(tc) > 1:
        s, e, st, tg = i1
        for k in range(1, len(tc)):   # stop checked first when one candle touches both
            hi, lo = tc[k, 1], tc[k, 2]
            if (lo <= st) if s > 0 else (hi >= st):
                line(f"     -> STOPPED at {st:.2f} in candle #{k + 1} ({tt[k]}), {s * (st - e):+.0f} pts"); break
            if (hi >= tg) if s > 0 else (lo <= tg):
                line(f"     -> TARGET hit at {tg:.2f} in candle #{k + 1} ({tt[k]}), {s * (tg - e):+.0f} pts"); break
        else:
            line(f"     -> still open, last close {tc[-1, 3]:.2f} ({s * (tc[-1, 3] - e):+.0f} pts)")

    side_gap = 'LONG' if gap > 0.2 else 'SHORT' if gap < -0.2 else 'either'
    line(f"  C1: LONG trigger = 15-min close > {h:.2f} (stop on close < {l:.2f}); "
         f"SHORT trigger = close < {l:.2f} (stop on close > {h:.2f}); gap favours {side_gap}")
    if h - l > 123:
        line("  C1 note: wide 1st candle (> 123 pts) -> lower win rate (48%), consider skipping")

    # RESIST. / SUPPORT rules: C1H (or the #2 high) near PDH / a round number, C1L (or #2 low) near PDL / a round number
    def near_what(p, prev, name):
        tags = [f"{name} {prev:.0f}"] if abs(p - prev) <= NEAR else []
        k = near_round(p)
        return tags + ([f"round {k}"] if k else [])
    hi2 = tc[1, 1] if tc is not None and len(tc) > 1 else None
    lo2 = tc[1, 2] if tc is not None and len(tc) > 1 else None
    for nm, p in (('C1H', h), ('#2 high', hi2)):
        tags = near_what(p, pdh, 'PDH') if p is not None else []
        if tags:
            line(f"  RESIST.: {nm} {p:.2f} is near {' and '.join(tags)} -> resistance, favours the SHORT side / caution on longs"); break
    for nm, p in (('C1L', l), ('#2 low', lo2)):
        tags = near_what(p, pdl, 'PDL') if p is not None else []
        if tags:
            line(f"  SUPPORT: {nm} {p:.2f} is near {' and '.join(tags)} -> support, favours the LONG side / caution on shorts"); break

    if tc is not None and len(tc) > 1:
        line(f"  C1 so far ({nxt[0]}):")
        for k in range(1, len(tc)):
            cl = tc[k, 3]
            pos = 'ABOVE C1H' if cl > h else 'BELOW C1L' if cl < l else 'inside'
            wick = (' (wick above C1H)' if tc[k, 1] > h else ' (wick below C1L)' if tc[k, 2] < l else '') if pos == 'inside' else ''
            line(f"     #{k + 1} {tt[k]}  O {tc[k, 0]:.2f} H {tc[k, 1]:.2f} L {tc[k, 2]:.2f} C {cl:.2f}  -> close {pos}{wick}")
        sig = next((k for k in range(1, len(tc)) if tc[k, 3] > h or tc[k, 3] < l), None)
        traps = [k for k in range(1, sig if sig is not None else len(tc))
                 if (tc[k, 1] > h or tc[k, 2] < l) and l <= tc[k, 3] <= h]
        for k in traps:
            line(f"     TRAP: #{k + 1} ({tt[k]}) wicked {'above C1H' if tc[k, 1] > h else 'below C1L'} but closed inside -> ignore / fade it")
        if sig is None:
            line("     no breakout close yet -> keep watching both triggers")
        else:
            s = 1 if tc[sig, 3] > h else -1; side = 'LONG' if s > 0 else 'SHORT'
            conf = ('pending (next candle not closed yet)' if sig + 1 >= len(tc) else
                    'CONFIRMED' if (tc[sig + 1, 3] > h if s > 0 else tc[sig + 1, 3] < l) else 'NOT confirmed')
            stopped = next((k for k in range(sig + 1, len(tc)) if (tc[k, 3] < l if s > 0 else tc[k, 3] > h)), None)
            note = '' if sig + 1 <= 3 else ' (late signal #4+, weaker)'
            if (side == 'LONG' and gap < -0.2) or (side == 'SHORT' and gap > 0.2):
                note += ' (AGAINST the gap, weaker)'
            if any((s > 0 and tc[k, 2] < l) or (s < 0 and tc[k, 1] > h) for k in traps):
                note += ' (opposite-side wick trap first, weaker)'
            line(f"     {side} signal at #{sig + 1} ({tt[sig]}) close {tc[sig, 3]:.2f}{note} | next-candle confirmation: {conf}")
            # CONFIRM rule: a later candle CLOSES beyond PLC-H / PDH (long) or PLC-L / PDL (short)
            for nm, lvl in ((('PLC-H', plch), ('PDH', pdh)) if s > 0 else (('PLC-L', plcl), ('PDL', pdl))):
                k = next((k for k in range(sig, len(tc)) if (tc[k, 3] > lvl if s > 0 else tc[k, 3] < lvl)), None)
                line(f"     CONFIRM {nm} {lvl:.2f}: " + (f"closed {'above' if s > 0 else 'below'} at #{k + 1} ({tt[k]})"
                                                          if k is not None else 'not yet'))
            if stopped is not None:
                line(f"     -> STOPPED: #{stopped + 1} ({tt[stopped]}) closed {'below C1L' if s > 0 else 'above C1H'} at {tc[stopped, 3]:.2f}")
            else:
                tgts = [x for x in (RES if s > 0 else SUP) if (x['lvl'] > tc[-1, 3] if s > 0 else x['lvl'] < tc[-1, 3])][:2]
                line(f"     -> in trade, last close {tc[-1, 3]:.2f} ({s * (tc[-1, 3] - tc[sig, 3]):+.0f} pts from signal close)"
                     + (" | next " + ('resistance ' if s > 0 else 'support ') + ', '.join(f"{x['lvl']:.0f}" for x in tgts) if tgts else ''))
        both = (any(tc[k, 3] > h for k in range(1, len(tc))) and any(tc[k, 3] < l for k in range(1, len(tc))))
        if both:
            line("     RANGE DAY: closes beyond BOTH C1H and C1L -> book profits quickly")
    elif tc is not None:
        line("  (only the 1st candle is in the CSV yet; refresh the data after 9:45 to check the C1 trigger)")
else:
    line("\n(After 9:30, re-run with --c1 OPEN HIGH LOW CLOSE of the 1st candle for exact triggers.)")
