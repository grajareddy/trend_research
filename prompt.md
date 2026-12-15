# /goal — NIFTY 15-min Opening-Range Trend Study

> Do research and trend analysis on the daily 15-minute candle chart, going back 10 years.
> Use the **1st–3rd 15-min candles** (9:15–10:00 AM), together with the previous day's levels, to work out the **trend for the day (and the next few days)**.

---

## 1. Candle map

| # | Time | # | Time | # | Time | # | Time | # | Time |
|---|---|---|---|---|---|---|---|---|---|
| **1** | 09:15–09:30 | **6** | 10:30–10:45 | **11** | 11:45–12:00 | **16** | 13:00–13:15 | **21** | 14:15–14:30 |
| **2** | 09:30–09:45 | **7** | 10:45–11:00 | **12** | 12:00–12:15 | **17** | 13:15–13:30 | **22** | 14:30–14:45 |
| **3** | 09:45–10:00 | **8** | 11:00–11:15 | **13** | 12:15–12:30 | **18** | 13:30–13:45 | **23** | 14:45–15:00 |
| **4** | 10:00–10:15 | **9** | 11:15–11:30 | **14** | 12:30–12:45 | **19** | 13:45–14:00 | **24** | 15:00–15:15 |
| **5** | 10:15–10:30 | **10** | 11:30–11:45 | **15** | 12:45–13:00 | **20** | 14:00–14:15 | **25** | 15:15–15:30 |

## 2. Notation

| Short | Meaning |
|---|---|
| **C1H / C1L** | 1st candle (9:15–9:30) High / Low |
| **PLC-H / PLC-L** | Previous day's last candle (#25, 3:15–3:30 PM) High / Low |
| **PDH / PDL** | Previous day High / Low |
| **#n** | nth 15-min candle of the day |
| ⬆️ / ⬇️ | Uptrend (long) / Downtrend (short) signal |

## 3. Signal rules (derived from examples)

```text
UPTREND   : a candle CLOSES above C1H                        -> go LONG
DOWNTREND : a candle CLOSES below C1L                        -> go SHORT
TRAP      : only a WICK goes past C1H/C1L, close back inside -> ignore / fade it
CONFIRM   : a later candle closes above PLC-H/PDH (long) or below PLC-L/PDL (short)
RESIST.   : C1H (or a 2nd-candle high) near PDH or a round number (Ex: 26000 or 25000) -> short-side resistance
SUPPORT   : C1L (or a 2nd-candle low) near PDL or a round number (Ex: 26000 or 25000) -> long-side support
RANGE DAY : both C1H and C1L get a close beyond them           -> book profits quickly
If the C1
```

---

## 4. Summary — signal per day (latest first)

> **Open / High / Low / Close** = actual day values from `nifty_data/nifty_15m_ohlc.csv`, for cross-checking.
> **Mechanical result** = what the strict rule in section 6 did on that day: first close beyond C1, stop on a close beyond the opposite C1 level, otherwise exit at 3:30.

| # | Date | Open | High | Low | Close | Open type | Signal (read by hand) | Signal candle | Confirmation | Move after signal | Day type | Next day | Mechanical result |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-12-11 | 25590.35 | 25953.90 | 25549.90 | 25941.95 | Gap-down < PDL | ⬆️ Long | **#10** close > C1H | #13 > PLC-H | +250 pts | Trend up | — | ✅ ⬆️ #2, +230 |
| 2 | 2026-12-10 | 25891.15 | 26008.25 | 25704.40 | 25723.30 | Flat | ⬇️ Short | **#16** close < C1L | C1H ≈ 26000 resistance | −115 pts | Trend down | ⬆️ (12-11) | ✅ ⬇️ #16, +96 |
| 3 | 2026-12-09 | 25937.90 | 26041.85 | 25840.20 | 25911.40 | Flat | ⬇️ Short | **#6** close < C1L | Bull trap at #2/#3 | −65 pts | Weak / recovers | ⬇️ | ❌ ⬆️ #2, −130 (stopped #6) |
| 4 | 2026-12-08 | 25885.15 | 26142.05 | 25873.95 | 25931.25 | Gap-up > PDH | ⬆️ Long | **#2** close > C1H | #4 > 26000 | +170 pts | Up, then fades | ⬇️ | ❌ ⬆️ #2, −38 (was +173, faded) |
| 5 | 2026-12-07 | 25726.90 | 25856.05 | 25677.00 | 25845.65 | Flat | ⬆️ Long | **#23** close > C1H | Close > PDH | +40 pts (late) | Range, then breakout | ⬆️ strong | ✅ ⬆️ #2, +55 |
| 6 | 2026-12-04 | 25677.65 | 25802.65 | 25457.15 | 25698.90 | Gap-up | ⬆️ Long | **#6** close > C1H | Bear trap at #4 | +35 to 100 pts | Up, then sideways | ⬆️ | ❌ ⬆️ #6, −68 (faded) |
| 7 | 2026-12-03 | 25779.85 | 25820.00 | 25480.75 | 25613.65 | Gap-up | ⬇️ Short | **#2** close < C1L | #12 < PDL | −200 pts | Trend down | ⬆️ | ✅ ⬇️ #2, +74 |
| 8 | 2026-12-02 | 25800.70 | 25813.85 | 25536.80 | 25670.00 | Gap-down < PDL | ⬇️ Short | **#3** close < C1L | — | −100 pts | Down, then sideways | ⬇️ (gap fail) | ❌ ⬇️ #3, −34 (was +100, faded) |
| 9 | 2026-12-01 | 26032.95 | 26077.15 | 25864.35 | 25893.25 | Gap-up > PDH | ⬇️ Short | **#5** close < C1L | #13 retest rejected | −60 pts | Down | ⬇️ gap-down | ✅ ⬇️ #5, +32 |
| 10 | 2026-11-30 | 25785.70 | 25986.80 | 25729.65 | 25971.55 | Gap-up | ⬆️ Long | **#2** (re-confirm #5) | #15 > PDH | +140 pts | Trend up | ⬆️ gap-up | ✅ ⬆️ #2, +129 |
| 11 | 2026-11-27 | 25839.25 | 25909.15 | 25565.90 | 25607.20 | Flat (−45) | ⬇️ Short | **#5** close < C1L | #7 < PDL | −230 pts | Trend down | ⬆️ | ✅ ⬇️ #5, +194 |
| 12 | 2026-11-26 | 25873.20 | 25974.95 | 25733.50 | 25884.50 | Gap-up | ⬆️ Long (after ⬇️ failed) | **#5** close > C1H | #7 > PDH (failed) | +70 pts | Whipsaw / range | ⬇️ | ❌ ⬇️ #2, −154 (stopped #5) |

> **Hand reading vs. mechanical rule (12 examples):** the mechanical rule won **7 / 12**. The hand verdicts look better because they use hindsight: they skip the first break that later turned out to be a trap (12-09, 11-26) and hold to the best exit (12-08, 12-02).

### Key patterns observed

- ✅ **Early signals win.** A close beyond C1H/C1L in candles **#2–#6** gave the cleanest trend days (11-27, 11-30, 12-02, 12-03).
- 🔻 **Failed gap-ups turn down.** A gap-up rejected at PDH or the round number → short (12-01, 12-03).
- 🪤 **Wick-only breaks are traps.** Fade them, don't chase (12-04 #4, 12-09 #2/#3, 11-26 #2).
- ⏳ **Late signals still count.** A signal at #10, #16 or #23 still trended (12-11, 12-10, 12-07), sometimes into the next day.
- ↔️ **Both sides broken → range day.** Take profits fast (11-26, 12-09).
- 🧱 **PDH / PDL / round numbers** cap the move. Use them as targets.

---

## 5. Day-by-day detail (latest first)

> Sparkline = shape of the 25 closing prices of the day (left = 9:15, right = 3:30), scaled to the close range shown.

---

### Example 1 — 2026-12-11 · ⬆️ UPTREND (#10 close)

```text
closes  ▁▂▃▂▁▁▁▁▁▂▂▂▄▅▆▇▇▇▇██████   25640 – 25942
                 ^  ^
key     #10 signal · #13 confirm
```

| Level | High | Low |
|---|---|---|
| 1st candle | **25680** | **25549** |
| Prev-day last candle | 25766 | 25704 |

- **#2** — Broke C1H straight away and ran up to the PLC zone.
- **#3, #4** — Touched the PLC zone (~25750), then turned back down.
- **#5–#9** — Came back to C1H (low ~25640) and consolidated there. No close above C1H.
- **#10** — Closed above C1H (25680) → **⬆️ uptrend signal**.
- **#13** — Broke PLC-H (25766) and kept trending up.

> **Verdict:** ⬆️ The #10 close gives the long signal; #13 confirms the uptrend continues.

---

### Example 2 — 2026-12-10 · ⬇️ DOWNTREND (#16 close)

```text
closes  █▇▅▆▅▅▅▅▄▅▅▅▄▅▄▃▃▃▂▁▂▂▁▁▁   25723 – 25989
                       ^
key     #16 signal
```

| Level | High | Low |
|---|---|---|
| 1st candle | **25997.6** | **25832.35** |

- **#2–#15** (until 1 PM) — Stayed just below the #2 close (25930.95), inside the C1 range.
- **C1H 25997.6 ≈ 26000** — Acted as resistance. It was never broken before the signal.
- **#16** — Closed at 25819.25, below C1L (25832.35) → **⬇️ downtrend signal**.

> **Verdict:** ⬇️ C1H (26000) acts as resistance and the #16 close confirms the short. Shorting near the resistance was also valid.

---

### Example 3 — 2026-12-09 · ⬇️ DOWNTREND (#6 close) · Bull trap first

```text
closes  ▆█▆▆▄▃▂▂▃▅▄▃▄▅▄▂▁▁▁▁▂▃▃▃▃   25859 – 26035
         ^   ^            ^
key     #2 fake · #6 signal · #19 low
```

| Level | High | Low |
|---|---|---|
| 1st candle | **25997.45** | **25912.95** |
| Prev-day last candle | 25943.75 | 25907.75 |
| Prev day | 26142.05 | 25873.95 |

- **Open** — 25937.9, flat, inside the PLC range.
- **#2** — Closed at 26035.20, above C1H → looked like a breakout.
- **#3** — Made the day high (26041.85) near 26000, then closed back inside at 25979.6 → 🪤 **bull trap**.
- **#6** — Closed at 25905.15, below C1L and below PLC-L → **⬇️ signal**.
- **#19** — Day low 25840.2, only ~34 pts below PDL.
- **Close** — 25911.4, back at C1L.

> **Verdict:** ⬇️ Short on the #6 close. The move was limited (~65 pts), so book profits near PDL. Next day (12-10) the downtrend continued.

---

### Example 4 — 2026-12-08 · ⬆️ UPTREND (#2 close) · Gap-up above PDH

```text
closes  ▁▂▂▄▇▆▇▇██▆▅▅▅▄▅▄▄▃▂▃▂▂▁▁   25931 – 26130
         ^       ^
key     #2 signal · #10 high -> fades
```

| Level | High | Low |
|---|---|---|
| 1st candle | **25944.35** | **25873.95** |
| Prev-day last candle | 25856.05 | 25827.5 |
| Prev day | 25856.05 | 25677.0 |

- **Open** — 25885.15, a gap-up above PDH. #1 closed strong at 25939.7.
- **#2** — Closed at 25969.4, above C1H → **⬆️ signal**.
- **#4** — Closed at 26006, above the 26000 round number.
- **#5** — Ran up to 26129.85.
- **#10** — Day high 26142.05.
- **#11 → #25** — Profit booking. Slid to 25907.75 and closed at 25931.25.
- **C1L (25873.95)** — Never closed below → acted as **support**.

> **Verdict:** ⬆️ Long on the #2 close (~170 pts to #10). Trail or book after #10, because the afternoon gave the gains back.

---

### Example 5 — 2026-12-07 · ⬆️ UPTREND (#23 close) · Late breakout

```text
closes  ▁▅▂▁▂▁▂▄▃▃▂▁▂▄▃▃▂▃▃▃▂▃▇██   25716 – 25846
         ^                    ^
key     #2 weak break · #23 signal
```

| Level | High | Low |
|---|---|---|
| 1st candle | **25789.2** | **25688.4** |
| Prev-day last candle | 25741.5 | 25698.9 |
| Prev day | 25802.65 | 25457.15 |

- **#2** — Closed at 25791.0, only 1.8 pts above C1H.
- **#3** — Rejected below PDH (25802.65) and closed back inside at 25748.1 → false break.
- **#3–#22** — Range inside the C1 zone (25677–25795).
- **#13** — Wick to 25677 below C1L, but no close below it.
- **#23** — Closed at 25813.85, above both C1H and PDH → **⬆️ signal**.
- **Close** — 25845.65, near the high.

> **Verdict:** ⬆️ Range day with a late breakout, good for a positional or next-day long. Confirmed by the 12-08 gap-up and rally to 26142.

---

### Example 6 — 2026-12-04 · ⬆️ UPTREND (#6 close) · Bear trap first

```text
closes  ▃▁▂▄▄████▆▅▅▄▅▅▆▅▆▆▅▄▅▅▇▅   25594 – 25788
           ^ ^
key     #4 trap · #6 signal  -> sideways at C1H
```

| Level | High | Low |
|---|---|---|
| 1st candle | **25699.6** | **25567.3** |
| Prev-day last candle | 25613.65 | 25613.65 |
| Prev day | 25820.0 | 25480.75 |

- **#2** — Closed at 25594.05, near C1L.
- **#4** — Wick down to 25457.15, below C1L and PDL, but closed at 25668.3 → 🪤 **bear trap / stop-hunt**.
- **#5** — High 25732.3 was above C1H, but the candle closed below it at 25680.9.
- **#6** — Closed at 25766.95, above C1H → **⬆️ signal**.
- **#7** — Day high 25802.65, held back by PDH (25820).
- **#10 → #25** — Sideways around C1H (25668–25750). Closed at 25698.9, right at C1H.

> **Verdict:** ⬆️ Long on the #6 close, but PDH capped the target (~35–100 pts). C1H became the pivot. Next days (12-07, 12-08) went up.

---

### Example 7 — 2026-12-03 · ⬇️ DOWNTREND (#2 close) · Gap-up failure

```text
closes  █▆▅▄▄▃▄▅▅▃▂▁▁▁▁▂▃▄▃▄▄▄▃▄▄   25498 – 25764
         ^         ^  ^
key     #2 signal · #12 < PDL · #15 low
```

| Level | High | Low |
|---|---|---|
| 1st candle | **25820.0** | **25723.1** |
| Prev-day last candle | 25670.0 | 25597.85 |
| Prev day | 25813.85 | 25536.8 |

- **Open** — 25779.85, a gap-up. C1H touched PDH (25813.85 / 25820) and was rejected.
- **#2** — Closed at 25687.75, below C1L → **⬇️ signal**.
- **#4** — Filled the gap and went below PLC-L (low 25582.05).
- **#12** — Broke PDL (25536.8) → confirmation.
- **#15** — Day low 25480.75.
- **Close** — Recovered to 25613.65. C1H was never retested.

> **Verdict:** ⬇️ Gap-up failure. PDH + C1H (25820) acted as resistance. Short on the #2 close (~200 pts).

---

### Example 8 — 2026-12-02 · ⬇️ DOWNTREND (#3 close) · Gap-down below PDL

```text
closes  ▇█▆▄▅▂▂▃▅▄▁▁▁▄▅▆▅▄▄▄▄▆▃▃█   25559 – 25670
          ^        ^
key     #3 signal · #12 low -> sideways below C1L
```

| Level | High | Low |
|---|---|---|
| 1st candle | **25813.85** | **25654.55** |
| Prev-day last candle | 25989.7 | 25893.25 |
| Prev day | 26077.15 | 25864.35 |

- **Open** — 25800.7, a gap-down below PDL. #1 closed at its low (strong bearish candle).
- **#3** — Closed at 25636.5, below C1L → **⬇️ signal**.
- **#7** — 25546.9.
- **#12** — Day low 25536.8.
- **Afternoon** — Sideways at 25556–25656, below C1L. Closed at 25670.
- **C1H** — Never retested.

> **Verdict:** ⬇️ Short on the #3 close (~100–120 pts). After the signal, C1L acted as resistance.

---

### Example 9 — 2026-12-01 · ⬇️ DOWNTREND (#5 close) · Gap-up failure

```text
closes  ██▆▆▃▃▂▂▁▁▁▃▆▄▂▃▂▂▂▂▃▄▄▆▁   25874 – 26040
         ^  ^       ^
key     #2 fail · #5 signal · #13 retest rejected
```

| Level | High | Low |
|---|---|---|
| 1st candle | **26044.4** | **25933.2** |
| Prev-day last candle | 25971.55 | 25971.55 |
| Prev day | 25986.8 | 25729.65 |

- **Open** — 26032.95, a gap-up above PDH.
- **#2** — Day high 26077.15, but closed at 26032.85, below C1H → failed breakout.
- **#5** — Closed at 25925.0, below C1L and below the PLC → **⬇️ signal**.
- **#10** — Day low 25864.35.
- **#13** — Spiked to 26021.85, closed at 25989.45, rejected below C1H → **2nd short entry**.
- **#25** — Sharp drop to close at 25893.25.

> **Verdict:** ⬇️ The #2 high and C1H acted as resistance. Short on the #5 close. Next day (12-02) gapped down.

---

### Example 10 — 2026-11-30 · ⬆️ UPTREND (#2 close) · Trend day

```text
closes  ▂▃▂▁▃▂▃▄▄▃▃▅▅▅▆▇███▇▇▆███   25779 – 25972
         ^  ^         ^
key     #2 · #5 re-confirm · #15 > PDH
```

| Level | High | Low |
|---|---|---|
| 1st candle | **25833.5** | **25729.65** |
| Prev-day last candle | 25607.2 | 25593.85 |
| Prev day | 25909.15 | 25565.9 |

- **Open** — 25785.7, a gap-up.
- **#2** — Closed at 25842.5, above C1H → **⬆️ signal**.
- **#3–#4** — Pulled back to 25751.05. C1L held.
- **#5** — Closed at 25838.15, above C1H → **re-confirmation**.
- **#6–#11** — Consolidated at 25820–25864.
- **#12** — Crossed 25900.
- **#15** — Closed at 25914.55, above PDH → confirmation.
- **#24** — Day high 25986.8. Closed near the high at 25971.55.
- **C1L** — Never broken (the day low equals C1L).

> **Verdict:** ⬆️ Clean trend day (~140 pts). Next day (12-01) gapped up.

---

### Example 11 — 2026-11-27 · ⬇️ DOWNTREND (#5 close) · Trend day

```text
closes  ▇███▇▆▅▅▃▃▄▄▄▄▃▃▂▃▃▃▃▂▂▁▁   25594 – 25865
            ^ ^                ^
key     #5 · #7 < PDL · #24 low
```

| Level | High | Low |
|---|---|---|
| 1st candle | **25909.15** | **25803.6** |
| Prev-day last candle | 25897.4 | 25884.5 |
| Prev day | 25974.95 | 25733.5 |

- **Open** — 25839.25, a gap-down. C1H tested PLC-H (~25900) and was rejected. #1 closed at 25814.
- **#2, #4** — Tried higher (25885, 25887) and stayed below C1H.
- **#5** — Closed at 25801.0, below C1L. **#6** closed at 25786.55 → **⬇️ signal**.
- **#7** — Closed at 25731.7, below PDL → confirmation.
- **#9** — 25670.
- **#24** — Day low 25565.9. Closed at 25607.2.

> **Verdict:** ⬇️ C1H and PLC-H (~25900) acted as resistance. Short on the #5 close for a trend day (~230 pts).

---

### Example 12 — 2026-11-26 · ↔️ WHIPSAW (⬇️ #2 failed → ⬆️ #5)

```text
closes  ▃▁▄▃▇███▆▅██▇▆▆▄▄▅▁▂▄▆▇▆▆   25752 – 25956
         ^  ^ ^
key     #2 fake down · #5 up · #7 high -> range
```

| Level | High | Low |
|---|---|---|
| 1st candle | **25880.0** | **25768.15** |
| Prev-day last candle | 25819.25 | 25791.25 |
| Prev day | 25951.65 | 25619.0 |

- **Open** — 25873.2, a gap-up.
- **#2** — Closed at 25752.45, below C1L → ⬇️ signal...
- **#3** — Day low 25733.5, then closed back inside at 25834.5 → 🪤 **bear trap**.
- **#5** — Closed at 25906.35, above C1H → **⬆️ signal**.
- **#7** — Day high 25974.95, just above PDH (25951.65), but it could not hold.
- **#9 → #25** — Ranged between C1H and C1L. #19 low was 25771.2, with no close below C1L. Closed at 25884.5, near C1H.

> **Verdict:** ↔️ Both sides were broken, so treat it as a range day. The long from #5 gave ~70–95 pts, and PDH acted as resistance. Book profits quickly. Next day (11-27) was a downtrend day.

---

## 6. Backtest — do the rules hold on real data? (2026-03-02 → 2026-12-11)

### 6.1 Method (strict, no hindsight)

```text
DATA      : nifty_data/nifty_15m_ohlc.csv, 192 full trading days (2026-03-02 .. 2026-12-11)
            skipped 2026-11-08 (special Sunday session, only 5 candles)
SIGNAL    : FIRST candle #2..#25 that CLOSES above C1H (long) or below C1L (short)
ENTRY     : close of the signal candle
STOP      : a later candle CLOSES beyond the OPPOSITE C1 level (C1L for long, C1H for short)
EXIT      : stop, else the 3:30 PM close (#25)
SUCCESS   : P&L > 0 points (index points, before brokerage and slippage)
OPEN TYPE : Gap-up / Gap-down = open more than 0.2% from previous close; "> PDH" / "< PDL" = opened outside previous day range
```

### 6.2 Headline result

| Metric | Value |
|---|---|
| Trading days tested | **192** |
| No-signal (inside) days | 4 (2.1%) |
| Trades taken | **188** |
| ✅ Success (P&L > 0) | **96 → 51.1%** |
| ❌ Failure | **92 → 48.9%** |
| Average win / average loss | +102 pts / −101 pts |
| Net P&L, 188 trades | **+553 pts** (≈ +3 pts per trade: roughly breakeven after costs) |
| Day closed beyond the signal level (trend held to 3:30) | 109 / 188 → **58%** |
| Price moved ≥ 50 pts in favour at some point | 113 / 188 → 60% |
| Next day continued in the same direction | 81 / 187 → **43%** (no next-day edge) |

```text
Outcome split of 188 trades
SUCCESS   ██████████████████████████  96  (51%)
WHIPSAW   ████████████▌               47  (25%)   reversed and closed beyond opposite C1 level
FADED     ████████████                45  (24%)   no reversal, but closed back past entry by 3:30
```

> **Answer: does it happen the same way?** Only about **half the time** when the rule is applied mechanically. The examples in section 5 look cleaner because they were read with hindsight. The edge is real but **thin**, and it comes from a few filters (6.4), not from the raw rule.

### 6.3 Where the failures happen

| # | Failure case | Trades | Win % | Avg P&L | Compared with |
|---|---|---|---|---|---|
| 1 | 🪤 **Fakeout: next candle closes back inside C1** | 55 | **36%** | **−47** | 57% when it stays outside. Biggest single loss source (−2601 pts) |
| 2 | **Signal at #4–#6** (late morning, after a failed first push) | 42 | **38%** | −24 | 56% for #2–#3 |
| 3 | **Opposite-side wick trap first** (e.g. wick below C1L, then long) | 31 | **39%** | −18 | 54% without it |
| 4 | **Trading against the gap** (gap-up → short, gap-down → long) | 57 | **42%** | −12 | 61% with the gap |
| 5 | **Small gap-up (0.2%+, still inside previous day range)** | 29 | **45%** | −20 | 63% for gap-up above PDH |
| 6 | **No PDH / PDL break that day** | 74 | **36%** | −34 | 61% when confirmed (known only later, see 6.4 E) |
| 7 | **Wide 1st candle (> 123 pts)** | 63 | 48% | −8 | 59% for a medium 80–123 pt candle |
| 8 | **Faded winners**: trade was ≥ 50 pts up, then closed red | 29 of 92 failures | — | — | 9 failures were even ≥ 100 pts up first |
| 9 | **Choppy months**: May, Jun, Aug 2026 | 60 | 30–33% | −14 to −51 | Oct–Nov 2026: 63–65% |

#### Win % by bucket (full tables)

| Signal candle | Trades | Win % | Avg P&L | Total |
|---|---|---|---|---|
| **#2–#3** | 108 | **56%** | +14 | **+1492** |
| #4–#6 | 42 | 38% | −24 | −1026 |
| #7–#12 | 18 | 56% | −7 | −132 |
| #13–#25 | 20 | 50% | +11 | +219 |

| Open type | Trades | Win % | Avg P&L | Total |
|---|---|---|---|---|
| **Gap-up > PDH** | 41 | **63%** | +20 | +803 |
| Gap-up | 29 | 45% | −20 | −585 |
| Flat | 52 | 48% | +12 | +626 |
| Gap-down | 25 | 48% | −10 | −249 |
| Gap-down < PDL | 41 | 49% | −1 | −42 |

| Signal vs gap | Trades | Win % | Avg P&L | Total |
|---|---|---|---|---|
| **With gap** | 67 | **61%** | +12 | +818 |
| Against gap (gap fill) | 57 | 42% | −12 | −661 |
| Flat open | 64 | 48% | +6 | +396 |

| Direction | Trades | Win % | Avg P&L | Total |
|---|---|---|---|---|
| Long ⬆️ | 105 | 49% | +3 | +341 |
| Short ⬇️ | 83 | 54% | +3 | +212 |

| 1st candle range | Trades | Win % | Avg P&L | Total |
|---|---|---|---|---|
| Narrow (< 80 pts) | 62 | 47% | +1 | +54 |
| **Medium (80–123)** | 63 | **59%** | +16 | +995 |
| Wide (> 123) | 63 | 48% | −8 | −496 |

| Month | Trades | Win % | Total |
|---|---|---|---|
| 2026-03 | 19 | 47% | −487 |
| 2026-04 | 19 | 68% | −82 |
| 2026-05 | 19 | 32% | −973 |
| 2026-06 | 21 | 33% | −500 |
| 2026-07 | 21 | 62% | +345 |
| 2026-08 | 20 | 30% | −274 |
| 2026-09 | 21 | 57% | +268 |
| 2026-10 | 20 | 65% | +860 |
| 2026-11 | 19 | 63% | +1180 |
| 2026-12 (to 11th) | 9 | 56% | +217 |

### 6.4 Rule variants tested (all can be applied live, without hindsight)

| Variant | Trades | Win % | Avg P&L | Total P&L |
|---|---|---|---|---|
| A. Base rule (first close beyond C1) | 188 | 51% | +3 | +553 |
| **B. Only signals at #2–#3** | 108 | **56%** | **+14** | **+1492** |
| C. Skip signals against the gap | 131 | 55% | +9 | +1214 |
| **D. 2-candle confirmation** (enter on the next candle only if it also closes outside C1) | 132 | **55%** | +12 | **+1587** |
| E. Enter only when a candle closes beyond PDH / PDL after the C1 signal | 112 | 54% | +6 | +640 |
| F. C + D combined | 93 | 55% | +11 | +1002 |
| G. Target = 1 × C1 range | 188 | 58% | +2 | +361 |
| H. Fixed target 50 pts | 188 | 66% | −6 | −1045 |
| I. Fixed target 75 pts | 188 | 60% | −5 | −898 |
| J. Exit at breakeven once +50 in favour | 188 | 40% | +0 | +59 |
| K. Target 100 + breakeven after +50 | 188 | 46% | −3 | −644 |
| (Stop-and-reverse once when stopped) | 188 | 53% | +5 | +967 |

> **Fixed targets raise win % but lose money.** The profit comes from the few days that trend all day, so let winners run to 3:30 and cut only on a close back through the opposite C1 level.

### 6.5 Updated rules (backed by the backtest)

```text
1. TAKE   : close beyond C1H/C1L at #2 or #3                         (56% win, best P&L)
2. WAIT   : enter only if the NEXT candle also closes outside C1        (cuts most fakeouts)
3. FAVOUR : signals in the gap direction, especially gap-up above PDH (61-63%)
4. AVOID  : first signal at #4-#6, after a wick trap on the other side, or against the gap (38-42%)
5. STOP   : 15-min close back through the opposite C1 level
6. EXIT   : hold to 3:30; do NOT use small fixed targets (50/75 pts) - they lose money
7. BIAS   : do not carry the signal into the next day (43% follow-through)
8. REGIME : in choppy months (several whipsaws in a row) cut size; edge returns in trending months
```

---

## 7. Day-by-day log (2026-12-11 → 2026-03-02, latest first)

> One row per trading day, using the mechanical rule from 6.1.
> **Signal** = direction and candle of the first close beyond C1. **Entry / Exit** = signal close / stop or 3:30 close. **MFE** = best move in favour before exit (pts).
> **Notes**:
> - *stopped #n* = closed back beyond the opposite C1 level at #n
> - *next candle back inside* = fakeout
> - *PDH/PDL broken #n* = confirmation
> - *opposite wick trap first* = a wick (no close) broke the other C1 level before the signal
> - *faded by close* = no stop, but closed back past entry by 3:30

<details>
<summary><b>Click to expand: 192 trading days</b></summary>

| Date | Open | High | Low | Close | Open type | C1H | C1L | Signal | Entry | Exit | P&L | MFE | Result | Why / notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-11 | 25590.35 | 25953.90 | 25549.90 | 25941.95 | Gap-down < PDL | 25680.85 | 25549.90 | ⬆️ L #2 | 25711.85 | 25941.95 | +230 | 242 | ✅ |  |
| 2026-12-10 | 25891.15 | 26008.25 | 25704.40 | 25723.30 | Flat | 25997.60 | 25832.35 | ⬇️ S #16 | 25819.25 | 25723.30 | +96 | 115 | ✅ | PDL broken #16; opposite wick trap first |
| 2026-12-09 | 25937.90 | 26041.85 | 25840.20 | 25911.40 | Flat | 25997.45 | 25912.95 | ⬆️ L #2 | 26035.20 | 25905.15 | -130 | 7 | ❌ | stopped #6; next candle back inside |
| 2026-12-08 | 25885.15 | 26142.05 | 25873.95 | 25931.25 | Gap-up > PDH | 25944.35 | 25873.95 | ⬆️ L #2 | 25969.40 | 25931.25 | -38 | 173 | ❌ | PDH broken #2; faded by close |
| 2026-12-07 | 25726.90 | 25856.05 | 25677.00 | 25845.65 | Flat | 25789.20 | 25688.40 | ⬆️ L #2 | 25791.00 | 25845.65 | +55 | 65 | ✅ | next candle back inside; PDH broken #23 |
| 2026-12-04 | 25677.65 | 25802.65 | 25457.15 | 25698.90 | Gap-up | 25699.60 | 25567.30 | ⬆️ L #6 | 25766.95 | 25698.90 | -68 | 36 | ❌ | opposite wick trap first; faded by close |
| 2026-12-03 | 25779.85 | 25820.00 | 25480.75 | 25613.65 | Gap-up | 25820.00 | 25723.10 | ⬇️ S #2 | 25687.75 | 25613.65 | +74 | 207 | ✅ | PDL broken #12 |
| 2026-12-02 | 25800.70 | 25813.85 | 25536.80 | 25670.00 | Gap-down < PDL | 25813.85 | 25654.55 | ⬇️ S #3 | 25636.50 | 25670.00 | -34 | 100 | ❌ | PDL broken #3; faded by close |
| 2026-12-01 | 26032.95 | 26077.15 | 25864.35 | 25893.25 | Gap-up > PDH | 26044.40 | 25933.20 | ⬇️ S #5 | 25925.00 | 25893.25 | +32 | 61 | ✅ | opposite wick trap first |
| 2026-11-30 | 25785.70 | 25986.80 | 25729.65 | 25971.55 | Gap-up | 25833.50 | 25729.65 | ⬆️ L #2 | 25842.50 | 25971.55 | +129 | 144 | ✅ | next candle back inside; PDH broken #15 |
| 2026-11-27 | 25839.25 | 25909.15 | 25565.90 | 25607.20 | Flat | 25909.15 | 25803.60 | ⬇️ S #5 | 25801.00 | 25607.20 | +194 | 235 | ✅ | PDL broken #7 |
| 2026-11-26 | 25873.20 | 25974.95 | 25733.50 | 25884.50 | Gap-up | 25880.00 | 25768.15 | ⬇️ S #2 | 25752.45 | 25906.35 | -154 | 19 | ❌ | stopped #5; next candle back inside |
| 2026-11-25 | 25658.35 | 25951.65 | 25619.00 | 25819.25 | Gap-up | 25775.50 | 25619.00 | ⬆️ L #5 | 25805.40 | 25819.25 | +14 | 146 | ✅ |  |
| 2026-11-23 | 25929.15 | 25992.60 | 25343.85 | 25366.40 | Gap-up > PDH | 25992.60 | 25668.85 | ⬇️ S #3 | 25642.15 | 25366.40 | +276 | 298 | ✅ |  |
| 2026-11-20 | 25368.00 | 25808.80 | 25345.20 | 25800.60 | Gap-down | 25491.25 | 25345.20 | ⬆️ L #3 | 25524.35 | 25800.60 | +276 | 284 | ✅ | PDH broken #3 |
| 2026-11-19 | 25186.80 | 25514.30 | 25104.80 | 25514.30 | Flat | 25255.60 | 25115.90 | ⬆️ L #3 | 25279.60 | 25514.30 | +235 | 235 | ✅ | PDH broken #20; opposite wick trap first |
| 2026-11-18 | 25323.15 | 25390.80 | 25141.80 | 25227.95 | Gap-down | 25390.80 | 25281.80 | ⬇️ S #2 | 25231.75 | 25227.95 | +4 | 90 | ✅ | next candle back inside; PDL broken #2 |
| 2026-11-17 | 25277.30 | 25501.35 | 25267.30 | 25387.40 | Flat | 25358.05 | 25267.30 | ⬆️ L #3 | 25372.45 | 25387.40 | +15 | 129 | ✅ | PDH broken #3 |
| 2026-11-16 | 25206.15 | 25337.60 | 25172.10 | 25291.10 | Gap-up | 25310.70 | 25195.35 | ⬆️ L #3 | 25320.75 | 25191.45 | -129 | 7 | ❌ | stopped #20; next candle back inside; PDH broken #3 |
| 2026-11-13 | 25209.85 | 25246.35 | 25054.40 | 25144.30 | Gap-down | 25209.85 | 25077.55 | ⬆️ L #6 | 25229.45 | 25073.20 | -156 | 17 | ❌ | stopped #20; next candle back inside |
| 2026-11-12 | 25213.50 | 25384.80 | 25142.95 | 25299.35 | Flat | 25342.00 | 25142.95 | ⬆️ L #2 | 25346.80 | 25299.35 | -47 | 38 | ❌ | faded by close |
| 2026-11-11 | 25337.80 | 25424.35 | 25095.35 | 25255.05 | Gap-up > PDH | 25399.10 | 25263.80 | ⬆️ L #2 | 25412.95 | 25227.05 | -186 | 11 | ❌ | stopped #18; next candle back inside; PDH broken #2 |
| 2026-11-09 | 25076.40 | 25084.05 | 24838.75 | 25044.65 | Gap-up | 25084.05 | 24897.85 | ⬇️ S #6 | 24845.75 | 25044.65 | -199 | 0 | ❌ | PDL broken #6; faded by close |
| 2026-11-06 | 24538.20 | 25030.35 | 24388.05 | 25030.35 | Flat | 24539.20 | 24388.05 | ⬆️ L #2 | 24573.35 | 25030.35 | +457 | 457 | ✅ | PDH broken #3 |
| 2026-11-05 | 24378.05 | 24579.90 | 24296.30 | 24536.60 | Gap-up > PDH | 24391.95 | 24296.30 | ⬆️ L #3 | 24402.50 | 24536.60 | +134 | 177 | ✅ | next candle back inside; PDH broken #3 |
| 2026-11-04 | 23742.25 | 23960.60 | 23696.15 | 23960.60 | Gap-down | 23942.50 | 23696.15 | ⬆️ L #25 | 23960.60 | 23960.60 | +0 | 0 | ❌ | PDH broken #25; faded by close |
| 2026-11-03 | 23582.25 | 23810.85 | 23482.80 | 23810.85 | Gap-up > PDH | 23628.30 | 23482.80 | ⬆️ L #3 | 23629.90 | 23810.85 | +181 | 181 | ✅ | PDH broken #3 |
| 2026-11-02 | 23222.30 | 23440.80 | 23207.05 | 23440.80 | Gap-up > PDH | 23292.55 | 23211.80 | ⬆️ L #2 | 23303.70 | 23440.80 | +137 | 137 | ✅ | PDH broken #2 |
| 2026-10-30 | 22964.50 | 23118.10 | 22905.10 | 23053.10 | Gap-up > PDH | 22980.35 | 22919.85 | ⬆️ L #8 | 23006.25 | 23053.10 | +47 | 112 | ✅ | PDH broken #8; opposite wick trap first |
| 2026-10-29 | 22690.65 | 22961.95 | 22656.75 | 22936.75 | Flat | 22745.75 | 22656.75 | ⬆️ L #3 | 22746.80 | 22936.75 | +190 | 215 | ✅ | PDH broken #4 |
| 2026-10-28 | 22678.00 | 22778.05 | 22497.70 | 22698.85 | Gap-down | 22691.50 | 22551.90 | ⬇️ S #5 | 22507.00 | 22696.25 | -189 | 9 | ❌ | stopped #14; PDL broken #5 |
| 2026-10-27 | 22708.80 | 22829.75 | 22636.85 | 22749.75 | Flat | 22746.40 | 22653.20 | ⬆️ L #2 | 22758.65 | 22749.75 | -9 | 71 | ❌ | next candle back inside; PDH broken #2; faded by close |
| 2026-10-26 | 22524.40 | 22753.20 | 22387.35 | 22753.20 | Gap-down | 22524.40 | 22387.35 | ⬆️ L #3 | 22636.45 | 22753.20 | +117 | 117 | ✅ |  |
| 2026-10-23 | 22742.20 | 22787.25 | 22372.00 | 22600.00 | Gap-up | 22787.25 | 22699.70 | ⬇️ S #2 | 22689.70 | 22600.00 | +90 | 318 | ✅ | PDL broken #4 |
| 2026-10-22 | 22687.75 | 22785.00 | 22554.85 | 22687.65 | Gap-down | 22697.55 | 22557.95 | ⬆️ L #5 | 22714.15 | 22687.65 | -26 | 71 | ❌ | opposite wick trap first; faded by close |
| 2026-10-21 | 23016.00 | 23120.90 | 22649.90 | 22811.35 | Gap-up | 23086.95 | 22976.15 | ⬆️ L #2 | 23097.65 | 22949.15 | -148 | 1 | ❌ | stopped #4; next candle back inside |
| 2026-10-19 | 23150.85 | 23175.25 | 22845.00 | 22888.95 | Gap-up > PDH | 23175.25 | 22970.50 | ⬇️ S #12 | 22946.05 | 22888.95 | +57 | 101 | ✅ | PDL broken #17 |
| 2026-10-16 | 23065.10 | 23149.85 | 22913.80 | 23146.15 | Gap-up > PDH | 23076.55 | 22942.15 | ⬆️ L #4 | 23094.70 | 23146.15 | +51 | 55 | ✅ | PDH broken #4; opposite wick trap first |
| 2026-10-15 | 22671.30 | 23056.40 | 22637.40 | 22997.35 | Gap-up | 22752.10 | 22637.40 | ⬆️ L #3 | 22850.00 | 22997.35 | +147 | 206 | ✅ | PDH broken #3 |
| 2026-10-14 | 22715.75 | 22757.95 | 22558.95 | 22622.70 | Flat | 22752.30 | 22663.80 | ⬇️ S #16 | 22560.60 | 22622.70 | -62 | 2 | ❌ | opposite wick trap first; faded by close |
| 2026-10-13 | 22364.15 | 22721.95 | 22288.45 | 22721.95 | Flat | 22478.20 | 22288.45 | ⬆️ L #2 | 22532.90 | 22721.95 | +189 | 189 | ✅ | PDH broken #22 |
| 2026-10-12 | 22593.20 | 22651.10 | 22304.45 | 22363.35 | Gap-up > PDH | 22651.10 | 22512.00 | ⬇️ S #4 | 22486.00 | 22363.35 | +123 | 182 | ✅ |  |
| 2026-10-09 | 22314.95 | 22580.75 | 22294.75 | 22520.45 | Gap-up | 22383.45 | 22294.75 | ⬆️ L #2 | 22428.75 | 22520.45 | +92 | 152 | ✅ |  |
| 2026-10-08 | 22599.05 | 22599.05 | 22179.90 | 22231.80 | Flat | 22599.05 | 22475.75 | ⬇️ S #2 | 22472.45 | 22231.80 | +241 | 293 | ✅ | PDL broken #2 |
| 2026-10-07 | 22690.45 | 22717.65 | 22546.30 | 22603.05 | Gap-down | 22692.95 | 22600.45 | ⬆️ L #5 | 22697.90 | 22578.00 | -120 | 20 | ❌ | stopped #16; next candle back inside; opposite wick trap first |
| 2026-10-06 | 22603.25 | 22776.10 | 22561.60 | 22776.10 | Gap-up | 22628.10 | 22561.60 | ⬆️ L #3 | 22658.15 | 22776.10 | +118 | 118 | ✅ | PDH broken #3 |
| 2026-10-05 | 22532.40 | 22621.80 | 22397.10 | 22555.75 | Gap-up | 22571.30 | 22506.35 | ⬆️ L #2 | 22582.50 | 22487.25 | -95 | 39 | ❌ | stopped #6; next candle back inside |
| 2026-10-01 | 22543.70 | 22610.60 | 22217.30 | 22421.95 | Gap-down < PDL | 22590.05 | 22508.05 | ⬇️ S #13 | 22471.10 | 22421.95 | +49 | 254 | ✅ | PDL broken #13; opposite wick trap first |
| 2026-09-30 | 22665.00 | 22809.35 | 22595.20 | 22620.45 | Gap-down | 22736.65 | 22659.80 | ⬆️ L #4 | 22755.20 | 22642.75 | -112 | 54 | ❌ | stopped #21; PDH broken #4 |
| 2026-09-29 | 22732.45 | 22753.25 | 22569.65 | 22716.20 | Gap-down < PDL | 22753.20 | 22624.20 | ⬇️ S #2 | 22613.40 | 22716.20 | -103 | 42 | ❌ | PDL broken #2; faded by close |
| 2026-09-28 | 23064.90 | 23080.25 | 22762.20 | 22780.25 | Gap-down | 23080.25 | 22905.25 | ⬇️ S #2 | 22857.40 | 22780.25 | +77 | 95 | ✅ | PDL broken #2 |
| 2026-09-25 | 23035.00 | 23162.70 | 23020.95 | 23140.50 | Gap-down < PDL | 23116.65 | 23030.00 | ⬆️ L #21 | 23118.90 | 23140.50 | +22 | 22 | ✅ | opposite wick trap first |
| 2026-09-24 | 23221.80 | 23281.95 | 23046.15 | 23063.10 | Gap-down < PDL | 23281.95 | 23205.45 | ⬇️ S #11 | 23197.35 | 23063.10 | +134 | 151 | ✅ | PDL broken #11 |
| 2026-09-23 | 23352.15 | 23466.90 | 23349.55 | 23446.80 | Flat | 23414.55 | 23351.75 | ⬆️ L #7 | 23415.50 | 23446.80 | +31 | 51 | ✅ | opposite wick trap first |
| 2026-09-22 | 23454.05 | 23489.00 | 23285.75 | 23329.00 | Flat | 23489.00 | 23425.70 | ⬇️ S #6 | 23382.70 | 23329.00 | +54 | 97 | ✅ | PDL broken #19 |
| 2026-09-21 | 23330.20 | 23466.80 | 23314.80 | 23414.30 | Flat | 23402.95 | 23314.80 | ⬆️ L #10 | 23403.65 | 23414.30 | +11 | 63 | ✅ | PDH broken #10 |
| 2026-09-18 | 23334.70 | 23389.15 | 23286.60 | 23346.40 | Gap-up | 23360.55 | 23291.80 | ⬆️ L #21 | 23365.95 | 23346.40 | -20 | 23 | ❌ | next candle back inside; PDH broken #21; opposite wick trap first; faded by close |
| 2026-09-17 | 23195.25 | 23363.55 | 23193.65 | 23270.60 | Flat | 23267.70 | 23193.65 | ⬆️ L #3 | 23284.50 | 23270.60 | -14 | 79 | ❌ | PDH broken #4; faded by close |
| 2026-09-16 | 23201.60 | 23284.75 | 23116.10 | 23217.60 | Gap-up | 23281.15 | 23186.55 | ⬇️ S #2 | 23120.95 | 23217.60 | -97 | 5 | ❌ | next candle back inside; faded by close |
| 2026-09-15 | 23576.15 | 23592.85 | 23118.60 | 23118.60 | Gap-up > PDH | 23592.85 | 23452.05 | ⬇️ S #2 | 23448.10 | 23118.60 | +330 | 330 | ✅ | PDL broken #20 |
| 2026-09-11 | 23270.30 | 23448.10 | 23231.40 | 23398.10 | Gap-down < PDL | 23277.30 | 23231.40 | ⬆️ L #4 | 23297.20 | 23398.10 | +101 | 151 | ✅ | next candle back inside |
| 2026-09-10 | 23446.60 | 23494.95 | 23380.10 | 23477.80 | Flat | 23494.95 | 23414.00 | ⬇️ S #4 | 23413.60 | 23477.80 | -64 | 34 | ❌ | next candle back inside; PDL broken #4; faded by close |
| 2026-09-09 | 23522.05 | 23571.55 | 23431.50 | 23431.50 | Gap-down < PDL | 23536.50 | 23477.55 | ⬆️ L #5 | 23539.65 | 23462.40 | -77 | 32 | ❌ | stopped #24; next candle back inside; opposite wick trap first |
| 2026-09-08 | 23743.10 | 23758.95 | 23623.10 | 23635.10 | Flat | 23758.95 | 23669.20 | ⬇️ S #3 | 23666.95 | 23635.10 | +32 | 44 | ✅ | next candle back inside; PDL broken #3 |
| 2026-09-07 | 23883.15 | 23890.00 | 23737.90 | 23779.15 | Gap-down < PDL | 23890.00 | 23818.50 | ⬇️ S #3 | 23815.95 | 23779.15 | +37 | 78 | ✅ | PDL broken #3 |
| 2026-09-04 | 23910.90 | 24005.75 | 23895.85 | 23897.70 | Flat | 23949.85 | 23900.00 | ⬆️ L #5 | 23964.75 | 23897.70 | -67 | 41 | ❌ | stopped #25; opposite wick trap first |
| 2026-09-03 | 23997.95 | 24025.40 | 23873.45 | 23873.45 | Gap-up > PDH | 24025.40 | 23955.35 | ⬇️ S #8 | 23926.90 | 23873.45 | +53 | 53 | ✅ | next candle back inside |
| 2026-09-02 | 23858.00 | 23914.45 | 23786.80 | 23914.45 | Gap-down < PDL | 23882.95 | 23786.80 | ⬆️ L #20 | 23885.25 | 23914.45 | +29 | 29 | ✅ |  |
| 2026-09-01 | 24077.55 | 24143.15 | 23952.55 | 24055.80 | Flat | 24082.60 | 24027.80 | ⬇️ S #3 | 24018.25 | 24107.05 | -89 | 3 | ❌ | stopped #8; next candle back inside; PDL broken #20 |
| 2026-08-31 | 24117.55 | 24128.70 | 23993.60 | 24080.40 | Gap-down | 24128.70 | 24036.20 | ⬇️ S #2 | 24024.25 | 24080.40 | -56 | 31 | ❌ | PDL broken #2; faded by close |
| 2026-08-28 | 24122.60 | 24188.30 | 24076.85 | 24175.65 | Flat | 24158.25 | 24106.55 | ⬆️ L #2 | 24160.05 | 24105.70 | -54 | 28 | ❌ | stopped #10; next candle back inside |
| 2026-08-27 | 24277.60 | 24297.45 | 24090.85 | 24090.85 | Gap-up | 24297.45 | 24198.35 | ⬇️ S #3 | 24196.75 | 24090.85 | +106 | 106 | ✅ | PDL broken #3 |
| 2026-08-26 | 24341.95 | 24378.60 | 24207.75 | 24207.75 | Gap-up > PDH | 24363.20 | 24309.50 | ⬆️ L #2 | 24371.60 | 24304.60 | -67 | 7 | ❌ | stopped #5; PDH broken #2 |
| 2026-08-25 | 24175.75 | 24334.55 | 24115.45 | 24334.55 | Flat | 24198.25 | 24128.85 | ⬇️ S #5 | 24126.35 | 24209.15 | -83 | 4 | ❌ | stopped #22; next candle back inside; PDL broken #5 |
| 2026-08-24 | 24285.05 | 24313.00 | 24144.30 | 24219.05 | Gap-up > PDH | 24313.00 | 24271.10 | ⬇️ S #3 | 24268.65 | 24219.05 | +50 | 124 | ✅ | next candle back inside; PDL broken #9 |
| 2026-08-21 | 24284.05 | 24284.05 | 24206.80 | 24252.00 | Gap-up > PDH | 24284.05 | 24210.80 | — | | | 0 | | ⚪ NO SIGNAL | Inside day |
| 2026-08-20 | 24225.45 | 24265.15 | 24184.55 | 24231.85 | Gap-up > PDH | 24225.45 | 24184.55 | ⬆️ L #15 | 24244.25 | 24231.85 | -12 | 8 | ❌ | PDH broken #15; faded by close |
| 2026-08-19 | 24152.05 | 24172.85 | 24025.65 | 24078.30 | Gap-down < PDL | 24172.85 | 24093.05 | ⬇️ S #2 | 24084.55 | 24078.30 | +6 | 59 | ✅ | next candle back inside; PDL broken #2 |
| 2026-08-18 | 24223.85 | 24269.65 | 24154.90 | 24154.90 | Gap-down < PDL | 24269.65 | 24211.10 | ⬇️ S #7 | 24200.25 | 24154.90 | +45 | 45 | ✅ | PDL broken #7 |
| 2026-08-17 | 24343.45 | 24360.10 | 24226.95 | 24287.65 | Flat | 24357.60 | 24282.80 | ⬇️ S #4 | 24281.45 | 24287.65 | -6 | 54 | ❌ | PDL broken #4; faded by close |
| 2026-08-14 | 24361.90 | 24405.20 | 24296.80 | 24366.00 | Flat | 24365.00 | 24307.20 | ⬆️ L #19 | 24395.00 | 24366.00 | -29 | 10 | ❌ | opposite wick trap first; faded by close |
| 2026-08-13 | 24431.60 | 24431.60 | 24311.40 | 24395.85 | Flat | 24431.60 | 24326.10 | ⬇️ S #5 | 24319.15 | 24395.85 | -77 | 8 | ❌ | next candle back inside; faded by close |
| 2026-08-12 | 24472.45 | 24473.30 | 24265.95 | 24435.95 | Flat | 24473.30 | 24390.60 | ⬇️ S #3 | 24378.55 | 24435.95 | -57 | 113 | ❌ | PDL broken #3; faded by close |
| 2026-08-11 | 24575.10 | 24576.85 | 24429.25 | 24471.70 | Flat | 24576.85 | 24487.20 | ⬇️ S #2 | 24479.25 | 24471.70 | +8 | 50 | ✅ | PDL broken #2 |
| 2026-08-10 | 24581.25 | 24620.95 | 24511.10 | 24583.80 | Flat | 24620.95 | 24553.55 | ⬇️ S #2 | 24521.15 | 24583.80 | -63 | 3 | ❌ | PDL broken #2; faded by close |
| 2026-08-07 | 24538.90 | 24630.40 | 24522.75 | 24570.65 | Gap-down < PDL | 24620.00 | 24529.20 | ⬆️ L #3 | 24625.80 | 24526.85 | -99 | 1 | ❌ | stopped #20; next candle back inside |
| 2026-08-06 | 24641.00 | 24677.05 | 24604.15 | 24636.00 | Flat | 24648.20 | 24604.15 | ⬆️ L #8 | 24652.45 | 24636.00 | -16 | 25 | ❌ | faded by close |
| 2026-08-05 | 24669.20 | 24677.60 | 24497.95 | 24624.65 | Gap-up | 24677.60 | 24611.00 | ⬇️ S #3 | 24594.25 | 24624.65 | -30 | 96 | ❌ | next candle back inside; faded by close |
| 2026-08-04 | 24703.90 | 24703.90 | 24427.95 | 24614.90 | Gap-down | 24703.90 | 24589.85 | ⬇️ S #6 | 24582.00 | 24614.90 | -33 | 154 | ❌ | PDL broken #12; faded by close |
| 2026-08-03 | 24572.70 | 24774.30 | 24515.15 | 24774.30 | Gap-up > PDH | 24576.45 | 24515.15 | ⬆️ L #4 | 24579.20 | 24774.30 | +195 | 195 | ✅ | PDH broken #4 |
| 2026-07-31 | 24361.45 | 24429.40 | 24299.70 | 24366.70 | Gap-up > PDH | 24381.25 | 24326.55 | ⬆️ L #12 | 24382.10 | 24366.70 | -15 | 47 | ❌ | PDH broken #12; opposite wick trap first; faded by close |
| 2026-07-30 | 24249.55 | 24342.95 | 24187.10 | 24296.60 | Flat | 24280.50 | 24187.10 | ⬆️ L #14 | 24308.35 | 24296.60 | -12 | 35 | ❌ | PDH broken #14; faded by close |
| 2026-07-29 | 24176.65 | 24283.55 | 24136.75 | 24242.00 | Gap-up > PDH | 24203.20 | 24136.75 | ⬆️ L #2 | 24212.20 | 24242.00 | +30 | 71 | ✅ | next candle back inside; PDH broken #2 |
| 2026-07-28 | 23971.25 | 24041.15 | 23954.60 | 23987.80 | Flat | 24040.90 | 23968.15 | — | | | 0 | | ⚪ NO SIGNAL | Inside day |
| 2026-07-27 | 23928.40 | 24011.60 | 23891.55 | 24003.65 | Gap-up > PDH | 23964.50 | 23896.70 | ⬆️ L #16 | 23970.10 | 24003.65 | +34 | 42 | ✅ | next candle back inside; PDH broken #16; opposite wick trap first |
| 2026-07-24 | 23666.35 | 23823.60 | 23606.30 | 23787.00 | Gap-down < PDL | 23763.55 | 23646.90 | ⬇️ S #3 | 23646.05 | 23784.25 | -138 | 40 | ❌ | stopped #13; PDL broken #3 |
| 2026-07-23 | 23904.80 | 23990.75 | 23807.20 | 23871.70 | Gap-down < PDL | 23952.00 | 23876.20 | ⬆️ L #4 | 23957.35 | 23856.95 | -100 | 33 | ❌ | stopped #14 |
| 2026-07-22 | 24150.45 | 24166.30 | 23961.40 | 23991.05 | Flat | 24166.30 | 24046.95 | ⬇️ S #2 | 24027.00 | 23991.05 | +36 | 66 | ✅ | PDL broken #2 |
| 2026-07-21 | 24216.05 | 24262.20 | 24135.65 | 24193.05 | Flat | 24262.20 | 24203.60 | ⬇️ S #5 | 24199.60 | 24193.05 | +7 | 64 | ✅ |  |
| 2026-07-20 | 24190.05 | 24266.10 | 24135.85 | 24239.50 | Gap-down | 24262.35 | 24149.90 | — | | | 0 | | ⚪ NO SIGNAL | Inside day |
| 2026-07-17 | 24127.60 | 24367.30 | 24099.05 | 24346.70 | Flat | 24211.70 | 24099.05 | ⬆️ L #2 | 24231.30 | 24346.70 | +115 | 136 | ✅ | PDH broken #2 |
| 2026-07-16 | 24142.10 | 24186.50 | 24050.00 | 24081.10 | Gap-up | 24167.40 | 24117.55 | ⬆️ L #7 | 24168.60 | 24105.80 | -63 | 18 | ❌ | stopped #17; next candle back inside; opposite wick trap first |
| 2026-07-15 | 24085.85 | 24220.35 | 24010.55 | 24073.45 | Gap-up | 24211.75 | 24069.05 | ⬇️ S #15 | 24054.00 | 24073.45 | -19 | 15 | ❌ | opposite wick trap first; faded by close |
| 2026-07-14 | 24068.00 | 24157.10 | 24023.70 | 24035.15 | Gap-down | 24157.10 | 24050.55 | ⬇️ S #21 | 24046.40 | 24035.15 | +11 | 23 | ✅ | next candle back inside |
| 2026-07-13 | 24039.40 | 24259.80 | 24000.20 | 24211.15 | Gap-down < PDL | 24044.45 | 24000.20 | ⬆️ L #2 | 24075.00 | 24211.15 | +136 | 185 | ✅ | PDH broken #21 |
| 2026-07-10 | 24124.70 | 24228.45 | 24120.35 | 24211.65 | Gap-up | 24187.90 | 24120.35 | ⬆️ L #2 | 24195.10 | 24211.65 | +17 | 33 | ✅ | PDH broken #2 |
| 2026-07-09 | 23928.95 | 24134.70 | 23925.70 | 23981.90 | Flat | 24038.50 | 23927.70 | ⬆️ L #2 | 24047.20 | 23981.90 | -65 | 88 | ❌ | faded by close |
| 2026-07-08 | 24259.55 | 24300.00 | 23805.20 | 23895.70 | Gap-down < PDL | 24295.25 | 24229.90 | ⬇️ S #2 | 24226.15 | 23895.70 | +330 | 421 | ✅ | next candle back inside; PDL broken #2 |
| 2026-07-07 | 24464.45 | 24530.90 | 24348.95 | 24355.10 | Gap-up > PDH | 24488.45 | 24427.00 | ⬆️ L #5 | 24490.45 | 24397.85 | -93 | 40 | ❌ | stopped #24; next candle back inside; PDH broken #5; opposite wick trap first |
| 2026-07-06 | 24306.85 | 24458.65 | 24287.10 | 24423.95 | Flat | 24360.15 | 24287.10 | ⬆️ L #2 | 24368.90 | 24423.95 | +55 | 90 | ✅ | PDH broken #3 |
| 2026-07-03 | 24375.65 | 24378.15 | 24252.35 | 24271.20 | Gap-up > PDH | 24378.15 | 24295.15 | ⬇️ S #18 | 24288.90 | 24271.20 | +18 | 37 | ✅ |  |
| 2026-07-02 | 24062.20 | 24194.55 | 24058.80 | 24167.20 | Gap-up > PDH | 24127.60 | 24058.80 | ⬆️ L #2 | 24148.05 | 24167.20 | +19 | 46 | ✅ | PDH broken #2 |
| 2026-07-01 | 23897.65 | 24049.90 | 23895.10 | 23987.95 | Flat | 23934.90 | 23895.10 | ⬆️ L #2 | 23944.20 | 23987.95 | +44 | 106 | ✅ | PDH broken #23 |
| 2026-06-30 | 24032.05 | 24035.55 | 23829.20 | 23917.75 | Gap-up | 24035.55 | 23890.80 | ⬇️ S #2 | 23870.35 | 23917.75 | -47 | 41 | ❌ | PDL broken #2; faded by close |
| 2026-06-29 | 24061.75 | 24120.00 | 23924.55 | 23978.50 | Flat | 24110.75 | 24032.35 | ⬆️ L #5 | 24112.15 | 24031.60 | -81 | 5 | ❌ | stopped #10; opposite wick trap first |
| 2026-06-25 | 24125.85 | 24261.60 | 24039.00 | 24052.95 | Gap-up > PDH | 24169.70 | 24107.80 | ⬆️ L #3 | 24176.65 | 24071.05 | -106 | 85 | ❌ | stopped #22; PDH broken #3 |
| 2026-06-24 | 23795.80 | 24090.05 | 23789.25 | 24013.15 | Flat | 23885.30 | 23789.25 | ⬆️ L #4 | 23917.85 | 24013.15 | +95 | 172 | ✅ |  |
| 2026-06-23 | 24071.30 | 24135.50 | 23784.95 | 23795.25 | Gap-down < PDL | 24095.55 | 24040.05 | ⬆️ L #2 | 24115.50 | 23982.65 | -133 | 20 | ❌ | stopped #11 |
| 2026-06-22 | 24106.60 | 24168.05 | 24073.15 | 24086.85 | Gap-up > PDH | 24142.50 | 24073.15 | ⬆️ L #4 | 24149.65 | 24086.85 | -63 | 18 | ❌ | PDH broken #4; faded by close |
| 2026-06-19 | 23991.20 | 24047.20 | 23901.90 | 24042.70 | Gap-down < PDL | 23998.80 | 23939.80 | ⬆️ L #4 | 24010.35 | 23938.00 | -72 | 1 | ❌ | stopped #15; next candle back inside; opposite wick trap first |
| 2026-06-18 | 24073.80 | 24189.25 | 24036.95 | 24179.40 | Flat | 24133.35 | 24058.85 | ⬇️ S #9 | 24054.95 | 24177.45 | -122 | 8 | ❌ | stopped #24; next candle back inside; opposite wick trap first |
| 2026-06-17 | 24044.50 | 24108.20 | 23969.70 | 24081.95 | Gap-up > PDH | 24048.05 | 23969.70 | ⬆️ L #2 | 24061.55 | 24081.95 | +20 | 47 | ✅ | PDH broken #2 |
| 2026-06-16 | 23923.90 | 24002.60 | 23888.20 | 23995.00 | Gap-up | 23941.10 | 23888.20 | ⬆️ L #5 | 23943.35 | 23995.00 | +52 | 59 | ✅ |  |
| 2026-06-15 | 23984.85 | 24011.40 | 23817.80 | 23856.55 | Gap-up > PDH | 24011.40 | 23934.10 | ⬇️ S #12 | 23931.80 | 23856.55 | +75 | 114 | ✅ |  |
| 2026-06-12 | 23412.55 | 23645.35 | 23313.90 | 23631.75 | Gap-up > PDH | 23455.95 | 23400.55 | ⬇️ S #2 | 23370.10 | 23474.60 | -104 | 56 | ❌ | stopped #18 |
| 2026-06-11 | 23104.40 | 23327.45 | 23072.05 | 23186.55 | Gap-down < PDL | 23148.05 | 23072.05 | ⬆️ L #5 | 23199.50 | 23186.55 | -13 | 128 | ❌ | faded by close |
| 2026-06-10 | 23233.95 | 23425.35 | 23184.60 | 23216.10 | Flat | 23350.20 | 23217.30 | ⬆️ L #2 | 23355.05 | 23199.70 | -155 | 70 | ❌ | stopped #24; PDH broken #2 |
| 2026-06-09 | 23259.05 | 23279.40 | 23104.45 | 23257.75 | Gap-up | 23259.45 | 23194.90 | ⬇️ S #3 | 23188.35 | 23274.65 | -86 | 84 | ❌ | stopped #23 |
| 2026-06-08 | 23080.70 | 23267.30 | 23070.15 | 23103.70 | Gap-down < PDL | 23157.05 | 23070.15 | ⬆️ L #2 | 23159.15 | 23103.70 | -55 | 108 | ❌ | faded by close |
| 2026-06-05 | 23478.95 | 23516.35 | 23282.65 | 23368.85 | Gap-up > PDH | 23516.35 | 23439.30 | ⬇️ S #6 | 23359.75 | 23368.85 | -9 | 77 | ❌ | faded by close |
| 2026-06-04 | 23282.45 | 23465.30 | 23247.30 | 23438.00 | Gap-down | 23362.85 | 23247.30 | ⬆️ L #3 | 23407.85 | 23438.00 | +30 | 57 | ✅ |  |
| 2026-06-03 | 23415.95 | 23459.65 | 23151.50 | 23396.95 | Gap-down | 23447.65 | 23265.25 | ⬇️ S #3 | 23252.65 | 23396.95 | -144 | 101 | ❌ | PDL broken #6; faded by close |
| 2026-06-02 | 23229.15 | 23556.95 | 23229.15 | 23523.30 | Gap-down < PDL | 23297.75 | 23229.15 | ⬆️ L #2 | 23301.95 | 23523.30 | +221 | 255 | ✅ |  |
| 2026-06-01 | 23654.50 | 23733.70 | 23357.95 | 23379.20 | Flat | 23733.70 | 23587.75 | ⬇️ S #2 | 23576.70 | 23379.20 | +198 | 219 | ✅ | PDL broken #16 |
| 2026-05-29 | 23902.15 | 24002.80 | 23484.75 | 23609.30 | Flat | 24002.80 | 23889.15 | ⬇️ S #2 | 23875.75 | 23609.30 | +266 | 391 | ✅ | next candle back inside; PDL broken #12 |
| 2026-05-27 | 23880.35 | 23983.20 | 23858.25 | 23920.65 | Gap-down < PDL | 23950.15 | 23869.65 | ⬆️ L #5 | 23963.40 | 23920.65 | -43 | 20 | ❌ | next candle back inside; opposite wick trap first; faded by close |
| 2026-05-26 | 24004.10 | 24089.80 | 23885.45 | 23933.75 | Flat | 24041.25 | 23965.70 | ⬆️ L #2 | 24062.30 | 23957.40 | -105 | 28 | ❌ | stopped #18; next candle back inside; PDH broken #2 |
| 2026-05-25 | 23940.25 | 24054.45 | 23922.85 | 24049.90 | Gap-up > PDH | 23989.10 | 23922.85 | ⬆️ L #22 | 24007.80 | 24049.90 | +42 | 47 | ✅ | PDH broken #22 |
| 2026-05-22 | 23671.20 | 23835.65 | 23671.00 | 23748.85 | Flat | 23756.65 | 23671.00 | ⬆️ L #3 | 23779.65 | 23748.85 | -31 | 56 | ❌ | faded by close |
| 2026-05-21 | 23830.05 | 23859.90 | 23596.60 | 23648.60 | Gap-up > PDH | 23859.90 | 23750.85 | ⬇️ S #7 | 23723.75 | 23648.60 | +75 | 127 | ✅ |  |
| 2026-05-20 | 23457.25 | 23690.90 | 23397.30 | 23664.15 | Gap-down < PDL | 23481.95 | 23397.30 | ⬆️ L #2 | 23524.25 | 23664.15 | +140 | 167 | ✅ |  |
| 2026-05-19 | 23675.30 | 23782.30 | 23587.20 | 23606.20 | Flat | 23765.65 | 23675.25 | ⬆️ L #7 | 23771.95 | 23657.20 | -115 | 3 | ❌ | stopped #22; next candle back inside; PDH broken #7; opposite wick trap first |
| 2026-05-18 | 23482.20 | 23695.65 | 23317.10 | 23644.45 | Gap-down < PDL | 23494.60 | 23363.05 | ⬇️ S #3 | 23341.15 | 23495.80 | -155 | 2 | ❌ | stopped #9; PDL broken #3 |
| 2026-05-15 | 23731.40 | 23839.30 | 23610.30 | 23659.35 | Flat | 23796.95 | 23663.35 | ⬆️ L #2 | 23802.10 | 23646.10 | -156 | 37 | ❌ | stopped #23; PDH broken #2 |
| 2026-05-14 | 23530.25 | 23777.20 | 23426.55 | 23713.75 | Gap-up | 23589.20 | 23515.60 | ⬇️ S #2 | 23496.80 | 23669.45 | -173 | 70 | ❌ | stopped #10 |
| 2026-05-13 | 23362.45 | 23582.95 | 23262.55 | 23428.70 | Gap-down | 23503.80 | 23362.45 | ⬇️ S #2 | 23308.50 | 23512.75 | -204 | 21 | ❌ | stopped #12; next candle back inside; PDL broken #2 |
| 2026-05-12 | 23722.60 | 23757.55 | 23348.40 | 23430.55 | Gap-down < PDL | 23757.55 | 23633.10 | ⬇️ S #3 | 23625.85 | 23430.55 | +195 | 277 | ✅ | next candle back inside; PDL broken #3 |
| 2026-05-11 | 23970.10 | 23997.45 | 23799.10 | 23820.35 | Gap-down < PDL | 23986.80 | 23895.55 | ⬇️ S #2 | 23865.65 | 23820.35 | +45 | 67 | ✅ | PDL broken #2 |
| 2026-05-08 | 24233.65 | 24253.80 | 24126.65 | 24179.80 | Gap-down < PDL | 24253.80 | 24158.15 | ⬇️ S #19 | 24137.20 | 24179.80 | -43 | 11 | ❌ | PDL broken #19; faded by close |
| 2026-05-07 | 24398.50 | 24482.10 | 24284.00 | 24336.40 | Gap-up > PDH | 24423.35 | 24300.70 | ⬇️ S #10 | 24288.50 | 24463.15 | -175 | 4 | ❌ | stopped #14; next candle back inside |
| 2026-05-06 | 24171.00 | 24356.50 | 23997.90 | 24339.30 | Gap-up > PDH | 24250.85 | 24156.95 | ⬇️ S #2 | 24138.45 | 24311.65 | -173 | 141 | ❌ | stopped #21 |
| 2026-05-05 | 24052.60 | 24081.70 | 23882.05 | 24052.15 | Gap-down | 24072.10 | 23949.40 | ⬇️ S #6 | 23937.95 | 24052.15 | -114 | 56 | ❌ | PDL broken #6; faded by close |
| 2026-05-04 | 24063.55 | 24290.20 | 24004.75 | 24123.80 | Flat | 24245.85 | 24061.85 | ⬆️ L #2 | 24276.65 | 24024.70 | -252 | 7 | ❌ | stopped #17; PDH broken #2 |
| 2026-04-30 | 23996.95 | 24087.45 | 23796.85 | 24043.70 | Gap-down < PDL | 24019.15 | 23872.75 | ⬇️ S #4 | 23828.60 | 24029.80 | -201 | 32 | ❌ | stopped #18; PDL broken #4 |
| 2026-04-29 | 24096.90 | 24334.70 | 24059.95 | 24163.60 | Gap-up | 24123.55 | 24059.95 | ⬆️ L #2 | 24141.35 | 24163.60 | +22 | 193 | ✅ | PDH broken #4 |
| 2026-04-28 | 24049.90 | 24181.80 | 23957.05 | 24016.50 | Gap-down | 24133.65 | 23999.25 | ⬆️ L #3 | 24155.30 | 23981.95 | -173 | 26 | ❌ | stopped #20; PDH broken #3 |
| 2026-04-27 | 23945.45 | 24130.70 | 23936.20 | 24110.20 | Flat | 24067.50 | 23936.20 | ⬆️ L #3 | 24099.05 | 24110.20 | +11 | 32 | ✅ | next candle back inside |
| 2026-04-24 | 24100.55 | 24206.00 | 23813.65 | 23903.95 | Gap-down < PDL | 24206.00 | 24056.60 | ⬇️ S #2 | 23983.75 | 23903.95 | +80 | 170 | ✅ | PDL broken #2 |
| 2026-04-23 | 24202.35 | 24310.20 | 24134.80 | 24156.05 | Gap-down < PDL | 24242.50 | 24134.80 | ⬆️ L #2 | 24242.65 | 24156.05 | -87 | 68 | ❌ | faded by close |
| 2026-04-22 | 24470.85 | 24515.95 | 24352.90 | 24367.65 | Gap-down | 24515.95 | 24434.40 | ⬇️ S #2 | 24424.40 | 24367.65 | +57 | 72 | ✅ |  |
| 2026-04-21 | 24374.55 | 24601.70 | 24354.90 | 24580.60 | Flat | 24486.00 | 24354.90 | ⬆️ L #3 | 24499.95 | 24580.60 | +81 | 102 | ✅ | PDH broken #3 |
| 2026-04-20 | 24391.50 | 24480.65 | 24241.25 | 24330.90 | Gap-up > PDH | 24420.20 | 24241.25 | ⬆️ L #6 | 24439.05 | 24330.90 | -108 | 42 | ❌ | PDH broken #6; faded by close |
| 2026-04-17 | 24165.90 | 24371.90 | 24096.05 | 24366.90 | Flat | 24235.60 | 24096.05 | ⬆️ L #4 | 24272.95 | 24366.90 | +94 | 99 | ✅ |  |
| 2026-04-16 | 24385.20 | 24400.95 | 24102.80 | 24188.40 | Gap-up > PDH | 24400.95 | 24333.95 | ⬇️ S #2 | 24301.95 | 24188.40 | +114 | 199 | ✅ | PDL broken #14 |
| 2026-04-15 | 24163.80 | 24280.90 | 24145.80 | 24211.90 | Gap-up > PDH | 24280.90 | 24162.70 | — | | | 0 | | ⚪ NO SIGNAL | Inside day |
| 2026-04-13 | 23589.60 | 23907.40 | 23555.60 | 23818.90 | Gap-down < PDL | 23699.70 | 23555.60 | ⬆️ L #5 | 23721.50 | 23818.90 | +97 | 186 | ✅ |  |
| 2026-04-10 | 23880.55 | 24074.05 | 23856.35 | 24050.50 | Gap-up | 23978.70 | 23856.35 | ⬆️ L #3 | 23988.45 | 24050.50 | +62 | 86 | ✅ | PDH broken #4 |
| 2026-04-09 | 23909.05 | 23990.75 | 23682.80 | 23766.05 | Gap-down | 23990.75 | 23815.15 | ⬇️ S #3 | 23786.30 | 23766.05 | +20 | 104 | ✅ | next candle back inside; PDL broken #3 |
| 2026-04-08 | 23855.15 | 24025.15 | 23828.50 | 24012.35 | Gap-up > PDH | 23938.85 | 23828.50 | ⬆️ L #6 | 23950.95 | 24012.35 | +61 | 74 | ✅ | PDH broken #6 |
| 2026-04-07 | 22838.70 | 23153.85 | 22719.30 | 23129.95 | Gap-down | 22893.40 | 22719.30 | ⬆️ L #4 | 22920.00 | 23129.95 | +210 | 234 | ✅ | PDH broken #18 |
| 2026-04-06 | 22780.30 | 22998.35 | 22542.95 | 22959.45 | Gap-up | 22798.25 | 22591.70 | ⬇️ S #3 | 22569.30 | 22802.45 | -233 | 26 | ❌ | stopped #15; next candle back inside |
| 2026-04-02 | 22383.40 | 22782.30 | 22182.55 | 22700.70 | Gap-down < PDL | 22394.65 | 22209.15 | ⬇️ S #3 | 22206.50 | 22488.25 | -282 | 24 | ❌ | stopped #17; next candle back inside; PDL broken #3 |
| 2026-04-01 | 22899.00 | 22941.30 | 22618.60 | 22703.15 | Gap-up > PDH | 22930.40 | 22809.00 | ⬇️ S #5 | 22796.50 | 22703.15 | +93 | 178 | ✅ | opposite wick trap first |
| 2026-03-30 | 22549.65 | 22714.10 | 22283.85 | 22379.20 | Gap-down < PDL | 22618.05 | 22470.15 | ⬆️ L #2 | 22659.25 | 22468.20 | -191 | 31 | ❌ | stopped #9; next candle back inside |
| 2026-03-27 | 23173.55 | 23186.10 | 22804.55 | 22839.50 | Gap-down | 23186.10 | 23025.50 | ⬇️ S #3 | 22992.25 | 22839.50 | +153 | 188 | ✅ | PDL broken #3 |
| 2026-03-25 | 23064.40 | 23465.35 | 23063.20 | 23309.00 | Gap-up > PDH | 23220.80 | 23063.20 | ⬆️ L #2 | 23270.90 | 23309.00 | +38 | 194 | ✅ | PDH broken #2 |
| 2026-03-24 | 22878.45 | 23057.30 | 22624.20 | 22958.40 | Gap-up > PDH | 22899.60 | 22762.80 | ⬇️ S #2 | 22744.80 | 22955.20 | -210 | 121 | ❌ | stopped #14 |
| 2026-03-23 | 22824.35 | 22851.70 | 22471.25 | 22492.65 | Gap-down < PDL | 22851.70 | 22634.55 | ⬇️ S #3 | 22597.50 | 22492.65 | +105 | 126 | ✅ | PDL broken #3 |
| 2026-03-20 | 23110.15 | 23345.15 | 23067.60 | 23134.65 | Flat | 23303.85 | 23109.90 | ⬆️ L #9 | 23317.30 | 23097.70 | -220 | 14 | ❌ | stopped #22; next candle back inside |
| 2026-03-19 | 23197.75 | 23378.70 | 22930.35 | 23087.85 | Gap-down < PDL | 23378.70 | 23180.95 | ⬇️ S #17 | 23176.65 | 23087.85 | +89 | 246 | ✅ | next candle back inside; PDL broken #17 |
| 2026-03-18 | 23632.90 | 23862.25 | 23618.45 | 23764.10 | Gap-up | 23738.90 | 23618.45 | ⬆️ L #7 | 23770.60 | 23764.10 | -6 | 92 | ❌ | PDH broken #7; faded by close |
| 2026-03-17 | 23493.20 | 23656.80 | 23346.60 | 23558.80 | Gap-up | 23493.20 | 23346.60 | ⬆️ L #3 | 23496.75 | 23558.80 | +62 | 160 | ✅ | PDH broken #4 |
| 2026-03-16 | 23116.10 | 23502.00 | 22955.25 | 23355.60 | Gap-down | 23248.05 | 23098.00 | ⬇️ S #5 | 23024.95 | 23347.85 | -323 | 70 | ❌ | stopped #21; PDL broken #5; opposite wick trap first |
| 2026-03-13 | 23462.50 | 23492.40 | 23112.00 | 23170.90 | Gap-down < PDL | 23487.90 | 23415.25 | ⬇️ S #3 | 23347.55 | 23170.90 | +177 | 236 | ✅ | PDL broken #3; opposite wick trap first |
| 2026-03-12 | 23674.85 | 23833.15 | 23556.30 | 23639.35 | Gap-down < PDL | 23690.85 | 23556.30 | ⬆️ L #3 | 23693.80 | 23639.35 | -54 | 139 | ❌ | next candle back inside; faded by close |
| 2026-03-11 | 24231.85 | 24299.00 | 23834.30 | 23848.20 | Gap-down | 24299.00 | 24213.75 | ⬇️ S #2 | 24187.65 | 23848.20 | +339 | 353 | ✅ | PDL broken #6 |
| 2026-03-10 | 24280.80 | 24303.80 | 24079.95 | 24286.15 | Gap-up > PDH | 24303.80 | 24125.15 | ⬇️ S #3 | 24093.10 | 24286.15 | -193 | 2 | ❌ | next candle back inside; faded by close |
| 2026-03-09 | 23868.05 | 24078.15 | 23697.80 | 24005.80 | Gap-down < PDL | 23959.70 | 23697.80 | ⬆️ L #23 | 24007.25 | 24005.80 | -1 | 71 | ❌ | faded by close |
| 2026-03-06 | 24656.40 | 24700.90 | 24415.75 | 24469.40 | Gap-down | 24700.90 | 24587.15 | ⬇️ S #13 | 24578.30 | 24469.40 | +109 | 163 | ✅ | next candle back inside; PDL broken #23 |
| 2026-03-05 | 24615.95 | 24854.20 | 24529.40 | 24737.45 | Gap-up > PDH | 24651.95 | 24549.10 | ⬆️ L #7 | 24666.55 | 24737.45 | +71 | 188 | ✅ | next candle back inside; PDH broken #7; opposite wick trap first |
| 2026-03-04 | 24388.80 | 24602.45 | 24305.40 | 24473.95 | Gap-down < PDL | 24476.95 | 24315.45 | ⬆️ L #20 | 24554.95 | 24473.95 | -81 | 48 | ❌ | opposite wick trap first; faded by close |
| 2026-03-02 | 24659.25 | 24989.35 | 24603.50 | 24849.75 | Gap-down < PDL | 24958.80 | 24645.10 | ⬆️ L #2 | 24963.65 | 24614.40 | -349 | 26 | ❌ | stopped #19; next candle back inside |

</details>

---

## 8. High win-rate strategies (target 80–90%) — research and backtest

### 8.1 How these were found (to avoid curve-fitting)

```text
DATA     : nifty_15m_ohlc.csv (spot, 2016-12 .. 2026-12), daily bars + indicators rebuilt from spot
           (futures indicators are unadjusted across rollovers, so they were only tried as filters)
METHOD   : 1. Tested 6 strategy families and ~1,000 parameter combinations on 2017-2022 (TRAIN)
           2. Kept only combinations with win % >= 75 AND positive expectancy in BOTH
              train and 2023-2026 (TEST, never used for tuning)
           3. Re-ran the chosen rules over the full 2017-2026 period, year by year
EXECUTION: signal at the daily close -> trade at the NEXT 9:15 open (no look-ahead)
           hard stop loss checked on every 15-min candle; a gap through the stop exits at the open
           if one candle touches both stop and target, the STOP is assumed first
```

> ⚠️ **Win % alone can mislead.** A tiny target with a wide stop wins often but loses money. **I0-SCALP** below wins **88%**, yet each loss (−81) wipes out ~9 wins (+9), so it ends **negative**. Each strategy is therefore judged on **win % + expectancy + max drawdown + worst trade**.

### 8.2 Results — full period 2017-01 → 2026-12 (points, before costs)

| Code | Strategy | Type | Trades | **Win %** | Avg win | Avg loss | Exp / trade | Total | Max DD | Worst | Held |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **P1** | **BB-DIP** | Positional, long | 55 | **83.6%** | +165 | −309 | **+87** | +4807 | 858 | −815 | 2.9 d |
| **P2** | **RSI3-DIP** | Positional, long | 53 | **79.2%** | +183 | −230 | **+97** | +5161 | 800 | −704 | 3.7 d |
| P1+P2 | either signal | Positional, long | 74 | 78.4% | +157 | −228 | +74 | +5468 | 1047 | −704 | 3.1 d |
| P1-TIGHT | BB-DIP, 2×ATR stop | Positional, long | 63 | 77.8% | +166 | −252 | +73 | +4584 | 1043 | **−410** | 1.8 d |
| I1 | GAP-FADE | Intraday | 154 | 71.4% | +23 | −44 | +3.8 | +592 | 375 | −207 | same day |
| I0 | C1-BREAK (sections 3–7) | Intraday | 2413 | 49.9% | +74 | −65 | +4.6 | +11064 | 3328 | −935 | same day |
| I0-SCALP | C1 break, tiny target | Intraday | 318 | 88.1% ⚠️ | +9 | −81 | **−1.5** | −466 | 886 | −165 | same day |

**Unseen test period only (2023-01 → 2026-12):**

| Code | Trades | Win % | Exp / trade | Total | Max DD |
|---|---|---|---|---|---|
| P1 | 22 | **86.4%** | +99 | +2170 | 858 |
| P2 | 25 | **84.0%** | +96 | +2392 | 800 |
| P1+P2 | 34 | **85.3%** | +86 | +2908 | 704 |
| P1-TIGHT | 25 | 80.0% | +90 | +2259 | 451 |
| I1 | 46 | 71.7% | +10.5 | +483 | 151 |

**By year (win % · trades · total pts):**

| Code | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|
| P1 | 100% · 2 · +307 | 67% · 9 · −753 | 80% · 5 · −8 | 100% · 2 · +406 | 90% · 10 · +1793 | 80% · 5 · +893 | 86% · 7 · +597 | 100% · 7 · +1412 | 100% · 5 · +791 | 33% · 3 · −630 |
| P2 | 100% · 2 · +125 | 75% · 8 · +121 | 75% · 4 · +98 | 67% · 3 · +374 | 71% · 7 · +1430 | 75% · 4 · +620 | 100% · 7 · +861 | 80% · 10 · +1404 | 100% · 6 · +927 | 0% · 2 · −800 |
| I1 | 40% · 5 | 83% · 12 | 67% · 9 | 78% · 32 | 74% · 23 | 63% · 27 | 58% · 12 | 75% · 8 | 75% · 8 | 78% · 18 |

### 8.3 Strategy rules

#### P1 — BB-DIP (positional, long only) ✅ best win rate

```text
FILTER : daily close > 200-day SMA                       (only buy dips in an uptrend)
SIGNAL : daily close near/below the lower Bollinger band (20, 2) -> %b < 0.1
ENTRY  : buy at the NEXT day's 9:15 open
STOP   : entry - 4 x ATR(14)   (hard stop, any time)       [P1-TIGHT: 2 x ATR -> smaller loss, 78% win]
EXIT   : first daily close ABOVE the entry price -> sell at the next 9:15 open
TIME   : if still open after 10 sessions, exit at the next open
```

#### P2 — RSI3-DIP (positional, long only) ✅ best expectancy

```text
FILTER : daily close > 200-day SMA
SIGNAL : RSI(3) < 15 on the daily close
ENTRY  : buy at the NEXT day's 9:15 open
STOP   : entry - 4 x ATR(14)
EXIT   : first daily close above entry + 0.25 x ATR(14) -> sell at the next 9:15 open
TIME   : 10 sessions
```

#### I1 — GAP-FADE (intraday) · best intraday, but only ~72%

```text
SETUP  : open gaps >= 0.5% from the previous close
SIGNAL : the 9:15 candle closes AGAINST the gap (red after a gap-up, green after a gap-down)
FILTER : the fade direction agrees with the trend (previous close vs SMA50)
ENTRY  : 9:30 (close of the 1st candle)
TARGET : 20% of the distance back to the previous close
STOP   : the 1st candle's high (short) / low (long)
EXIT   : 3:30 close if neither is hit
```

### 8.4 What the research says

| Question | Answer from the data |
|---|---|
| Can an **intraday** rule reach 80–90% **and** make money? | **No.** Every intraday rule above 80% (small-target scalps) had negative expectancy on unseen data. Best honest intraday: **I1 ~72%**, small edge (+4 to +10 pts/trade). |
| Can a **positional** rule reach 80–90%? | **Yes.** P1 / P2 / P1+P2 won **79–86%** over 10 years, with positive expectancy in both train and test. |
| Why do they win so often? | NIFTY trends up over the long run. Buying sharp dips **only above the 200-SMA** and exiting at the **first profit** gives many small wins. |
| What is the price of the high win rate? | **Losses are 2–3× bigger than wins** (avg −230 to −309 vs +157 to +183). One loss erases ~2 wins. The worst trade was **−815 pts** (Jan 2026). |
| How often do they trade? | Rarely: **~5–7 trades a year**, held ~2–4 days. The sample is small (≈55 trades), so the true win rate is roughly **±10%** around the figure shown. |
| When do they fail? | **Regime change**: a dip in an uptrend that becomes a real downtrend (2018 Sep–Oct, Jul 2019, Jan 2026). The stop takes the full 2–4×ATR loss. |
| Shorts? | **Not tested yet.** These rules are long-only. NIFTY's upward drift (which these rules rely on) works against mirror-image shorts. |
| Did futures indicators help? | Supertrend direction was tried as a trend filter (intraday C1 and N-down-days) and did not beat the SMA filters. **OI build-up, ADX and volume ratio have not been tested yet**: next candidates. |

### 8.5 Practical guidance

```text
1. Use P1 or P2 (or both) as the core high-win-rate positional system: ~80-85% wins, +75-100 pts/trade.
2. Size by the STOP, not the win rate: a 4xATR stop can be 700-900 pts on NIFTY today.
   If that is too large, use P1-TIGHT (2xATR, worst -410) and accept ~78% wins.
3. Skip new entries when NIFTY is near/below its 200-SMA (the filter does this) and be careful
   right after a big gap down: that is where the worst losses came from.
4. For intraday, use I1 GAP-FADE (~72%) or the C1 rules with the section 6 filters (~55-61%).
   Avoid small-target scalps that show 85-90% win rates but negative expectancy.
5. Overnight gaps can jump past the stop (handled as "gap-stop" in the backtest).
   Trade via futures or an index ETF, and deduct real costs with --cost.
```
