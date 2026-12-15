# CLAUDE.md

Python scripts that download NIFTY data from the Zerodha Kite Connect API and backtest intraday and positional trading rules on it. Windows and PowerShell, with a local `.venv`. There is no git repo, no test suite and no linter.

`README.md` is the user-facing manual: run order, every CLI option, Kite API limits and output file formats. `prompt.md` is the research write-up: the C1 rules, backtest results and the strategy rules for P1, P2 and I1. Read the relevant section of those before changing trading logic. This file covers what they don't.

## Running things

```powershell
.\.venv\Scripts\python.exe -X utf8 <script> [args]
```

- Always pass `-X utf8`. The analysis scripts print emoji (✅ ⬆️ ⬇️), which crash or garble on the Windows console without it.
- **Run the top-level scripts from the repo root.** `kite_common/config.py` uses CWD-relative paths (`Path(".env")`, `Path("nifty_data")`). The `analysis/` scripts resolve paths from `__file__` (`ROOT`), so they work from any directory.
- Dependencies are in `requirements.txt` (kiteconnect, python-dotenv, pandas, pyarrow). The analysis scripts also use numpy, which pandas brings in.
- There are no tests. To check a change, rerun the affected script on a short range (for example `--start 2026-03-01`) and diff the output against the committed files in `nifty_data/`.

## Two halves that do not share code

**1. Data fetching** (needs a Kite login, network access and a paid Connect plan for historical data)

| File | Role |
|---|---|
| `get_personal_token.py` → `kite_common/auth.py` | Opens a browser login and catches the redirect on `127.0.0.1:8000`. **Rewrites `.env` completely** with only `KITE_API_KEY`, `KITE_API_SECRET` and `KITE_ACCESS_TOKEN`; any other keys are lost. The token expires daily. |
| `test_personal.py` | Smoke test: profile, holdings and the front-month future, then a candle fetch that is expected to fail on the Personal plan. |
| `historical_15min_candle.py` → `kite_common/futures.py` | Syncs the front and next-month NIFTY futures (15m, with OI) to `nifty_data/futures_raw/<SYMBOL>.parquet` and stitches the front month into `futures_front_15m.parquet`. |
| `export_nifty_analysis.py` | Writes spot 15m OHLC to `nifty_15m_ohlc.csv` (token `256265`) and daily continuous futures with indicators to `nifty_daily_fut_indicators.csv`. |
| `kite_common/history.py` | `fetch_chunked` splits requests to fit Kite's per-interval day limits, throttles to 0.4 s between calls and retries with backoff. `incremental_start` and `merge_csv` make every export incremental: dedupe on `date`, last write wins. |
| `kite_common/indicators.py` | The daily futures indicators: EMA, RSI, MACD, ATR, Bollinger, ADX, Supertrend and OI build-up. They are recomputed over the full history on every export so the EMA and RSI stay continuous. |

Note that `futures.fetch_candles` calls `historical_data` directly, without the chunking or throttling in `history.py`. That is fine for its 120-day initial lookback but not for longer ranges.

**2. Analysis** (offline; reads only the CSVs in `nifty_data/`, imports nothing from `kite_common`)

| File | Role |
|---|---|
| `analysis/c1_backtest.py` | Day-by-day 1st-candle breakout backtest. Writes `backtest_rows.csv`, `stats.md` and `daylog.md` (the table in `prompt.md` §7). |
| `analysis/c1_variants.py` | Prints the rule-variant comparison (A–L) used in `prompt.md` §6.4. |
| `analysis/strategies.py` | The shortlisted strategies (P1, P2, P1+P2, P1-TIGHT, I1, I0, I0-SCALP). It also serves as a library: `next_day_plan.py` imports `load`, the signals and `run_positional` from it. |
| `analysis/next_day_plan.py` | Prints tomorrow's levels, support/resistance zones and P1/P2/I1/C1 triggers from the official daily/weekly/monthly files (no longer reads the futures CSV). Uses today's partial 15m candles if present. Accepts `--asof` and `--c1 O H L C`. |
| `analysis/official_ohlc.py` | Reads the official daily/weekly/monthly files. Every analysis script takes daily close/high/low (and so SMA, RSI, ATR, %b, PDH/PDL, gaps) from it, falling back to 15m-built values for days it lacks. Entries, exits and stops still use 15m candles. |
| `analysis/strategy_lab.py` | Train/test parameter tuning across 6 strategy families. Writes `nifty_data/strategy_lab/`. |
| `analysis/pullback_explore.py`, `intraday_explore.py` | Grid scans. These **`exec()` slices of `strategy_lab.py` source**, split on the comment markers `# ---...--- strategies` and `# ---...--- metrics` and on the text between `def metrics` and `def fmt`. Renaming those markers or functions, or moving code across them, silently breaks both scripts. They also swap `sys.argv` so that `strategy_lab`'s argparse sees only its defaults. |

## Conventions and traps

- **Indentation differs by folder.** `kite_common/` and the top-level scripts use 2-space indents, typed signatures and a Google-style layout. `analysis/` uses 4 spaces and a terse research style: one-letter names, several statements per line, top-level script code. Match the file you're editing.
- **Trading logic is duplicated, not shared.** Daily-bar building, RSI, ATR, %b and the intraday stop/target simulator each exist separately in `strategies.py`, `strategy_lab.py` and both C1 scripts. A rule change in one does not affect the others. Update every copy, or say clearly which one you changed.
- **The numbers in `prompt.md` are generated output pasted in by hand.** §6 and §7 come from `c1_backtest.py` and `c1_variants.py` for 2026-03-01 onward; §8 comes from `strategies.py` and `strategy_lab.py`. If you change a rule, rerun the script and update the matching section, or flag that the section is now stale.
- **Backtest invariants** (keep these when editing simulators):
  - Only full sessions (exactly 25 fifteen-minute candles starting 09:15) are tested; other days are skipped.
  - There is no look-ahead. Positional signals use the daily close and enter at the next 09:15 open. Intraday features from the previous day must use `shift(1)`.
  - If one candle touches both the stop and the target, the stop is assumed first. A gap through a positional stop exits at the open (`gap-stop`).
  - Positional backtests start at index 200 to warm up the SMA200.
  - P&L is in NIFTY index points; `--cost` subtracts points per round trip.
- **Spot vs futures:** the strategies build their own indicators from **spot** official daily bars (`nifty_daily_ohlc.csv`). The futures indicator CSV is unadjusted across rollovers (Kite `continuous=True`), so its EMA, RSI, ATR and Supertrend jump at each expiry. `README.md` § "Analysis gotchas" lists the details.
- **Candle numbering:** `#1` is 09:15–09:30 and `#25` is 15:15–15:30. In code, candle `#n` is array index `n-1` (for example `cd[24]` is the last candle). C1H and C1L are candle #1's high and low.
- `.env` holds live API secrets and the access token. Never print, copy or commit it.
- `.github/modernize/` and `.claude/` are editor and agent tooling, not part of the project.

## Data layout (`nifty_data/`)

- `nifty_15m_ohlc.csv`: spot 15m data from 2016-12-14. Every analysis script reads it.
- `nifty_daily_ohlc.csv`: spot daily OHLC straight from Kite (`day` interval, last 10 years on first run). Its close is NSE's official close, which differs from the last 15m candle's close on ~90% of days (mean ~10 pts).
- `nifty_weekly_ohlc.csv`, `nifty_monthly_ohlc.csv`: resampled from the daily file by `export_nifty_analysis.py`, rebuilt in full each run. The analysis scripts read these.
- `nifty_weekly_ohlc_kite.csv`: Kite's own `week` candles (`history.fetch_weekly`), kept for cross-checking; identical to the resampled weeks for completed weeks. Kite buckets `week` candles in 7-day steps from `from_date`, so requests must start on a Monday, and it rejects `month`.
- `nifty_daily_fut_indicators.csv`: daily continuous futures with indicators. Delete it and rerun the export to backfill all history.
- `futures_raw/`, `futures_front_15m.parquet`: per-contract and stitched 15m futures.
- `backtest/<start>_<end|latest>/`, `strategies/<start>_<end|latest>/`, `strategy_lab/`: generated outputs. The folder name uses `latest` when `--end` is left at its default.
