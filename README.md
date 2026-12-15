# Kite NIFTY data scripts

## Setup

```powershell
.\.venv\Scripts\Activate.ps1
```

Create `.env` with `KITE_API_KEY` and `KITE_API_SECRET`. Set the Kite app
redirect URL to `http://127.0.0.1:8000`.

## Run order

1. `python get_personal_token.py` – browser login; writes `KITE_ACCESS_TOKEN` to `.env`. Repeat daily (tokens expire).
2. `python test_personal.py` – checks login and whether historical data is available on your plan.
3. `python historical_15min_candle.py` – syncs 15m NIFTY futures to `nifty_data/futures_raw/` and `nifty_data/futures_front_15m.parquet`.
4. `python export_nifty_analysis.py` – writes:
   - `nifty_data/nifty_15m_ohlc.csv` (spot 15m OHLC)
   - `nifty_data/nifty_daily_ohlc.csv` (spot daily OHLC from Kite's `day` candles; a run during market hours stores today's partial candle, which the next run overwrites)
   - `nifty_data/nifty_weekly_ohlc.csv`, `nifty_data/nifty_monthly_ohlc.csv` (resampled from the daily file; columns `date` = first session, `end` = last session so far, `days`, OHLC)
   - `nifty_data/nifty_weekly_ohlc_kite.csv` (Kite's own `week` candles, dated Monday, for cross-checking. They match the resampled weeks exactly; the only difference is that Kite leaves today's in-progress session out of the current week. Kite has no `month` interval, so there is no Kite monthly file.)
   - `nifty_data/nifty_daily_fut_indicators.csv` (daily continuous futures + indicators)

Historical data requires the paid Connect plan. Runs are incremental.

## Kite API restrictions

These limits are imposed by the **Zerodha Kite Connect API** (the historical data endpoint), not by this project. The code in `kite_common/history.py` is built around them.

| Kite API restriction | Limit | How this project handles it |
|---|---|---|
| Rate limit (historical data) | 3 requests/second | Calls are spaced at least 0.4 s apart (about 2.5 req/s). Rate-limit and network errors are retried with exponential backoff (up to 5 tries). |
| Max date range per call, `minute` | 60 days | Chunked into 59-day windows |
| Max date range per call, `3minute` / `5minute` / `10minute` | 100 days | Chunked into 99-day windows |
| Max date range per call, `15minute` / `30minute` | 200 days | Chunked into 199-day windows |
| Max date range per call, `60minute` | 400 days | Chunked into 399-day windows |
| Max date range per call, `day` | 2000 days | Chunked into 1999-day windows |
| Historical data access | Paid Kite Connect plan only (not the free Personal plan) | `test_personal.py` reports whether access is blocked |
| Access token validity | Expires daily | Re-run `get_personal_token.py` each day |
| Redirect URL | Must match the Kite app setting exactly | Local callback server on `http://127.0.0.1:8000` |

To backfill all ~10 years once Connect is active, delete
`nifty_data/nifty_daily_fut_indicators.csv` and run:

```powershell
.\.venv\Scripts\python.exe .\export_nifty_analysis.py
```

## Layout

- `kite_common/config.py` – paths, `.env` loading, authenticated client
- `kite_common/auth.py` – login flow
- `kite_common/futures.py` – futures lookup and 15m sync
- `kite_common/history.py` – chunked fetching, CSV merge
- `kite_common/indicators.py` – indicator calculations
- `analysis/c1_backtest.py` – 1st-candle breakout backtest (per-day log and stats)
- `analysis/c1_variants.py` – compares rule variants and filters
- `analysis/strategies.py` – backtests the high win-rate strategies (P1, P2, I1, …)
- `analysis/strategy_lab.py`, `pullback_explore.py`, `intraday_explore.py` – research and parameter scans

## 1st-candle (C1) breakout backtest

These scripts test the opening-range rules in `prompt.md`:

- **Signal:** the first 15-min candle (#2–#25) that closes above the 9:15 candle's high is a long, and one that closes below its low is a short.
- **Stop:** a later candle closes back beyond the opposite 1st-candle level.
- **Exit:** the stop, or otherwise the 3:30 PM close.

Both scripts read `nifty_data/nifty_15m_ohlc.csv`, so run step 4 above first to bring it up to date.

| Script | What it does |
|---|---|
| `analysis/c1_backtest.py` | Runs the base rule day by day and writes the results to a folder (see below) |
| `analysis/c1_variants.py` | Prints a comparison table of rule variants (A–L): early-only, with-gap, 2-candle confirmation, PDH/PDL break, profit targets, breakeven stop, stop-and-reverse |

`c1_backtest.py` writes three files to `nifty_data/backtest/<start>_<end>/`:

- `backtest_rows.csv`: one row per day, including OHLC, gap type, C1 high/low, signal, entry, exit, P&L, MFE and the failure reason
- `stats.md`: win/fail rate and win % tables by signal candle, direction, open type, gap direction, C1 range, fakeout, PDH/PDL confirmation, year and month
- `daylog.md`: the per-day markdown table used in `prompt.md` section 7

Options (both scripts):

| Option | Default | Meaning |
|---|---|---|
| `--start YYYY-MM-DD` | required | First day to test |
| `--end YYYY-MM-DD` | latest day in the CSV | Last day to test |
| `--csv PATH` | `nifty_data/nifty_15m_ohlc.csv` | Input 15-min OHLC file |
| `--out DIR` | `nifty_data/backtest/<start>_<end>` | Output folder (`c1_backtest.py` only) |

Examples:

```powershell
# Current study period (matches prompt.md section 6)
.\.venv\Scripts\python.exe -X utf8 .\analysis\c1_backtest.py  --start 2026-03-01
.\.venv\Scripts\python.exe -X utf8 .\analysis\c1_variants.py  --start 2026-03-01

# Previous 9 years in one run
.\.venv\Scripts\python.exe -X utf8 .\analysis\c1_backtest.py  --start 2017-01-01 --end 2025-12-31
.\.venv\Scripts\python.exe -X utf8 .\analysis\c1_variants.py  --start 2017-01-01 --end 2025-12-31

# One year at a time (separate output folder per year)
foreach ($y in 2017..2025) {
  .\.venv\Scripts\python.exe -X utf8 .\analysis\c1_backtest.py --start "$y-01-01" --end "$y-12-31"
}
```

Notes:

- Use `-X utf8` so the ✅ / ⬆️ symbols print correctly in the Windows console.
- Days with fewer than 25 candles are skipped and listed in the `skipped=` line. These are Muhurat or special sessions, half days and data gaps.
- P&L is in NIFTY index points, before brokerage and slippage.
- The CSV starts on 2016-12-14, so `--start 2017-01-01` is the earliest full year.

## High win-rate strategy backtest

`analysis/strategies.py` backtests the shortlisted strategies from `prompt.md` section 8 on `nifty_data/nifty_15m_ohlc.csv` for any date range. It builds daily bars and indicators (SMA, RSI, ATR, Bollinger) from the spot 15-min data itself.

| Code | Strategy | Type |
|---|---|---|
| `P1` | BB-DIP: close below lower Bollinger band while above SMA200, exit on the first close above entry, 4×ATR stop | Positional long |
| `P2` | RSI3-DIP: RSI(3) < 15 while above SMA200, exit on a close above entry + 0.25×ATR, 4×ATR stop | Positional long |
| `P1+P2` | Either signal, one position at a time | Positional long |
| `P1-TIGHT` | P1 with a 2×ATR stop | Positional long |
| `I1` | GAP-FADE: ≥ 0.5% gap and the 1st candle turns against it → fade toward the previous close | Intraday |
| `I0` | Original C1-breakout rule (for comparison) | Intraday |
| `I0-SCALP` | Tiny-target C1 scalp: a warning example of high win % but negative expectancy | Intraday |

```powershell
# All strategies, all data
.\.venv\Scripts\python.exe -X utf8 .\analysis\strategies.py --start 2017-01-01

# Only the unseen test period, selected strategies, 2 pts cost per round trip
.\.venv\Scripts\python.exe -X utf8 .\analysis\strategies.py --start 2023-01-01 --only P1 P2 P1+P2 --cost 2

# A single year
.\.venv\Scripts\python.exe -X utf8 .\analysis\strategies.py --start 2024-01-01 --end 2024-12-31
```

Output goes to `nifty_data/strategies/<start>_<end>/`:

- `summary.md`: win %, average win and loss, expectancy, profit factor, max drawdown, worst trade and losing streak, plus a by-year table
- `<CODE>_trades.csv`: every trade with signal day, entry and exit day, entry, stop, exit, reason (`exit` / `stop` / `gap-stop` / `time` / `target` / `eod`) and P&L

Execution assumptions:

- Positional signals use the daily close, and trades happen at the next 9:15 open.
- Stops are checked on every 15-min candle. A gap through the stop exits at the open.
- If one candle touches both the stop and the target, the stop is assumed to hit first.

### Next-day plan

`analysis/next_day_plan.py` reads the latest data and prints the plan for the next session:

- the previous day's levels and indicators (official daily bar), plus previous / current week and month
- support and resistance: horizontal zones where at least 2 references meet (monthly, weekly, daily and
  15-min swing highs/lows, previous day / week / month high-low-close, round numbers, SMAs), scored by
  how many references meet there and how often daily and weekly bars turned there
- whether P1 or P2 fires, or is already holding a position
- the gap-fade (I1) price thresholds
- the C1 breakout rules from `prompt.md` section 3 (CONFIRM, RESIST., SUPPORT, TRAP, RANGE DAY)

If the 15-min file already holds part of the next session, the plan uses its 1st candle and reports the
I1 / C1 status of the candles after it, so `--c1` is not needed.

```powershell
# Evening / before 9:15: plan from the latest close
.\.venv\Scripts\python.exe -X utf8 .\analysis\next_day_plan.py

# After 9:30: pass the 1st candle's open, high, low and close to get the exact intraday triggers
.\.venv\Scripts\python.exe -X utf8 .\analysis\next_day_plan.py --c1 25800 25860 25780 25850

# Replay the plan as it would have looked on an earlier day
.\.venv\Scripts\python.exe -X utf8 .\analysis\next_day_plan.py --asof 2026-01-19
```

Run `export_nifty_analysis.py` first so the CSV includes the latest session.

Research scripts (used to find the strategies above):

| Script | Purpose |
|---|---|
| `analysis/strategy_lab.py` | Tunes 6 strategy families on a train period, then re-tests them on an unseen test period (`--train-end`, `--test-start`, `--min-win`, `--cost`). Writes `nifty_data/strategy_lab/results.md` and trade CSVs |
| `analysis/pullback_explore.py` | Scans every positional dip-buy combination and lists those good in both train and test (`--min-win 75`) |
| `analysis/intraday_explore.py` | The same scan for the intraday strategies |

## Analysis gotchas before backtesting

1. **Shift features by 1 day** (`shift(1)`) before testing next-day returns: `close`, `oi`, `supertrend_dir`, and `oi_buildup` are only known after the 3:30 PM close.
2. **Warm-up NaNs:** expect NaNs in the first ~20 rows (`bb_*`, `vol_sma_20`, `adx_14`). Treat `ema_200` as unsettled for roughly the first 200 trading days.
3. **`continuous=True` distorts indicators:** Kite's continuous daily futures are unadjusted, not back-adjusted. Any rollover gap feeds straight into `ema_*`, `rsi_14`, `atr_14`, and `supertrend_10_3`.
4. **Filter rollover spikes in `oi_buildup`:** flag days where `abs(oi_change_pct) > 25` (or monthly expiry week) before trusting `short_covering` or `long_unwinding` counts.
5. **Re-run once to backfill columns:** delete `nifty_data/nifty_daily_fut_indicators.csv` and rerun the export once Connect is active so all 10 years populate cleanly.
