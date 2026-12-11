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

## Analysis gotchas before backtesting

1. **Shift features by 1 day** (`shift(1)`) before testing next-day returns: `close`, `oi`, `supertrend_dir`, and `oi_buildup` are only known after the 3:30 PM close.
2. **Warm-up NaNs:** expect NaNs in the first ~20 rows (`bb_*`, `vol_sma_20`, `adx_14`). Treat `ema_200` as unsettled for roughly the first 200 trading days.
3. **`continuous=True` distorts indicators:** Kite's continuous daily futures are unadjusted, not back-adjusted. Any rollover gap feeds straight into `ema_*`, `rsi_14`, `atr_14`, and `supertrend_10_3`.
4. **Filter rollover spikes in `oi_buildup`:** flag days where `abs(oi_change_pct) > 25` (or monthly expiry week) before trusting `short_covering` or `long_unwinding` counts.
5. **Re-run once to backfill columns:** delete `nifty_data/nifty_daily_fut_indicators.csv` and rerun the export once Connect is active so all 10 years populate cleanly.
