"""Exports NIFTY 15m spot OHLC and daily futures data with indicators.

Run: python export_nifty_analysis.py (with the .venv activated)
See README.md for prerequisites and analysis gotchas.
"""

from datetime import datetime

from kite_common.config import (
    DAILY_INDICATORS_PATH,
    DATA_DIR,
    SPOT_15M_PATH,
    get_client,
)
from kite_common.futures import get_active_nifty_futs
from kite_common.history import fetch_chunked, incremental_start, merge_csv
from kite_common.indicators import add_indicators

SPOT_TOKEN = 256265  # NIFTY 50 index


def export_spot_15m(kite, now: datetime) -> None:
  start = incremental_start(SPOT_15M_PATH, overlap_days=2)
  fresh = fetch_chunked(kite, SPOT_TOKEN, start, now, interval="15minute")
  if fresh.empty:
    return
  merged = merge_csv(SPOT_15M_PATH, fresh[["date", "open", "high", "low", "close"]])
  merged.to_csv(SPOT_15M_PATH, index=False)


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
  export_daily_futures(kite, now)
  print(f"Updated {SPOT_15M_PATH} and {DAILY_INDICATORS_PATH}")


if __name__ == "__main__":
  main()
