"""Exports NIFTY spot OHLC (15m, daily, weekly, monthly) and daily futures.

Run: python export_nifty_analysis.py (with the .venv activated)
See README.md for prerequisites and analysis gotchas.
"""

from datetime import datetime

import pandas as pd

from kite_common.config import (
    DAILY_INDICATORS_PATH,
    DATA_DIR,
    SPOT_15M_PATH,
    SPOT_DAILY_PATH,
    SPOT_MONTHLY_PATH,
    SPOT_WEEKLY_KITE_PATH,
    SPOT_WEEKLY_PATH,
    get_client,
)
from kite_common.futures import get_active_nifty_futs
from kite_common.history import (
    fetch_chunked,
    fetch_weekly,
    incremental_start,
    merge_csv,
)
from kite_common.indicators import add_indicators

SPOT_TOKEN = 256265  # NIFTY 50 index


def export_spot_15m(kite, now: datetime) -> None:
  start = incremental_start(SPOT_15M_PATH, overlap_days=2)
  fresh = fetch_chunked(kite, SPOT_TOKEN, start, now, interval="15minute")
  if fresh.empty:
    return
  merged = merge_csv(SPOT_15M_PATH, fresh[["date", "open", "high", "low", "close"]])
  merged.to_csv(SPOT_15M_PATH, index=False)


def export_spot_daily(kite, now: datetime) -> None:
  """Spot daily OHLC as Kite reports it (official session high/low/close).

  A run during market hours stores today's candle as it stands; the 5-day
  overlap on the next run overwrites it with the final values.
  """
  start = incremental_start(SPOT_DAILY_PATH, overlap_days=5)
  fresh = fetch_chunked(kite, SPOT_TOKEN, start, now, interval="day")
  if fresh.empty:
    return
  merged = merge_csv(
      SPOT_DAILY_PATH, fresh[["date", "open", "high", "low", "close"]]
  )
  merged.to_csv(SPOT_DAILY_PATH, index=False)


def export_spot_periods() -> None:
  """Weekly and monthly spot OHLC, resampled from the official daily file.

  Kite's historical API has no week or month interval. Each row is one
  calendar week (Mon-Sun) or month: `date` is its first trading day, `end`
  its last trading day so far, `days` the number of sessions in it. The
  current week and month are partial until they finish. Both files are
  rebuilt in full on every run.
  """
  if not SPOT_DAILY_PATH.exists():
    return
  daily = pd.read_csv(SPOT_DAILY_PATH)
  day = daily["date"].str[:10]
  stamp = pd.to_datetime(day)
  for path, freq in ((SPOT_WEEKLY_PATH, "W-SUN"), (SPOT_MONTHLY_PATH, "M")):
    grouped = daily.assign(day=day).groupby(stamp.dt.to_period(freq), sort=True)
    out = pd.DataFrame({
        "date": grouped["day"].first(),
        "end": grouped["day"].last(),
        "days": grouped.size(),
        "open": grouped["open"].first(),
        "high": grouped["high"].max(),
        "low": grouped["low"].min(),
        "close": grouped["close"].last(),
    })
    out.to_csv(path, index=False)


def export_spot_weekly_kite(kite, now: datetime) -> None:
  """Spot weekly OHLC straight from Kite's `week` candles (dated Monday).

  Kept beside the resampled weekly file so the two can be compared. Kite has
  no month interval, so there is no Kite monthly file.
  """
  start = incremental_start(SPOT_WEEKLY_KITE_PATH, overlap_days=14)
  fresh = fetch_weekly(kite, SPOT_TOKEN, start, now)
  if fresh.empty:
    return
  merged = merge_csv(
      SPOT_WEEKLY_KITE_PATH, fresh[["date", "open", "high", "low", "close"]]
  )
  merged.to_csv(SPOT_WEEKLY_KITE_PATH, index=False)


def export_daily_futures(kite, now: datetime) -> None:
  start = incremental_start(DAILY_INDICATORS_PATH, overlap_days=5)
  front_token = int(get_active_nifty_futs(kite).iloc[0]["instrument_token"])
  fresh = fetch_chunked(
      kite, front_token, start, now, interval="day", continuous=True, oi=True
  )
  if fresh.empty:
    return
  base = merge_csv(DAILY_INDICATORS_PATH, fresh)
  # Recompute over full history so EMAs / RSI stay continuous
  add_indicators(base).to_csv(DAILY_INDICATORS_PATH, index=False)


def main() -> None:
  DATA_DIR.mkdir(parents=True, exist_ok=True)
  kite = get_client()
  now = datetime.now()
  export_spot_15m(kite, now)
  export_spot_daily(kite, now)
  export_spot_periods()
  export_spot_weekly_kite(kite, now)
  export_daily_futures(kite, now)
  print(
      f"Updated {SPOT_15M_PATH}, {SPOT_DAILY_PATH}, {SPOT_WEEKLY_PATH},"
      f" {SPOT_WEEKLY_KITE_PATH}, {SPOT_MONTHLY_PATH} and"
      f" {DAILY_INDICATORS_PATH}"
  )


if __name__ == "__main__":
  main()
