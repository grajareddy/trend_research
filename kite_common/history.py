from datetime import datetime, timedelta
from pathlib import Path
import time

from kiteconnect import KiteConnect
from kiteconnect.exceptions import KiteException, NetworkException
import pandas as pd

# Kite's max date range per historical_data call, with a 1-day safety margin
MAX_DAYS_BY_INTERVAL = {
    "minute": 59,
    "3minute": 99,
    "5minute": 99,
    "10minute": 99,
    "15minute": 199,
    "30minute": 199,
    "60minute": 399,
    "day": 1999,
}
# `week` requests: whole weeks only (285 x 7), under Kite's 2000-day limit
WEEK_CHUNK_DAYS = 1995
MIN_REQUEST_GAP_SECONDS = 0.4  # Kite allows 3 req/sec; this gives 2.5
MAX_RETRIES = 5

_last_request_at = 0.0


def _throttle() -> None:
  """Enforces the minimum gap between consecutive API calls."""
  global _last_request_at
  wait = MIN_REQUEST_GAP_SECONDS - (time.monotonic() - _last_request_at)
  if wait > 0:
    time.sleep(wait)
  _last_request_at = time.monotonic()


def _fetch_with_retry(client: KiteConnect, **kwargs) -> list[dict]:
  """Throttled historical_data call; backs off on rate-limit/network errors."""
  for attempt in range(MAX_RETRIES):
    _throttle()
    try:
      return client.historical_data(**kwargs)
    except (NetworkException, KiteException) as exc:
      retryable = isinstance(exc, NetworkException) or (
          "too many" in str(exc).lower()
      )
      if not retryable or attempt == MAX_RETRIES - 1:
        raise
      time.sleep(2**attempt)
  return []


def fetch_chunked(
    client: KiteConnect,
    token: int,
    start_dt: datetime,
    end_dt: datetime,
    interval: str,
    continuous: bool = False,
    oi: bool = False,
) -> pd.DataFrame:
  """Fetches candles in windows that fit Kite's per-request day limit."""
  max_days = MAX_DAYS_BY_INTERVAL[interval]
  rows = []
  cursor_end = end_dt
  while cursor_end > start_dt:
    cursor_start = max(start_dt, cursor_end - timedelta(days=max_days))
    rows.extend(
        _fetch_with_retry(
            client,
            instrument_token=token,
            from_date=cursor_start,
            to_date=cursor_end,
            interval=interval,
            continuous=continuous,
            oi=oi,
        )
    )
    cursor_end = cursor_start - timedelta(seconds=1)

  df = pd.DataFrame(rows)
  if df.empty:
    return df
  df["date"] = pd.to_datetime(df["date"])
  return (
      df.drop_duplicates(subset=["date"], keep="last")
      .sort_values("date")
      .reset_index(drop=True)
  )


def fetch_weekly(
    client: KiteConnect, token: int, start_dt: datetime, end_dt: datetime
) -> pd.DataFrame:
  """Fetches Kite's own `week` candles as calendar weeks (Monday to Sunday).

  Kite groups `week` candles in 7-day steps counted from `from_date`, so every
  request starts on a Monday. A request may span at most 2000 days. Kite has
  no month interval. While the market is open, Kite returns the current day as
  an extra row stamped with its intraday time; that row is dropped, so the
  current week covers completed sessions only.
  """
  cursor = (start_dt - timedelta(days=start_dt.weekday())).replace(
      hour=0, minute=0, second=0, microsecond=0, tzinfo=None
  )
  rows = []
  while cursor <= end_dt:
    chunk_end = min(
        end_dt, cursor + timedelta(days=WEEK_CHUNK_DAYS) - timedelta(seconds=1)
    )
    rows.extend(
        _fetch_with_retry(
            client,
            instrument_token=token,
            from_date=cursor,
            to_date=chunk_end,
            interval="week",
        )
    )
    cursor += timedelta(days=WEEK_CHUNK_DAYS)

  df = pd.DataFrame(rows)
  if df.empty:
    return df
  df["date"] = pd.to_datetime(df["date"])
  df = df[df["date"].dt.hour == 0]  # drop today's intraday-stamped row
  return (
      df.drop_duplicates(subset=["date"], keep="last")
      .sort_values("date")
      .reset_index(drop=True)
  )


def merge_csv(path: Path, fresh: pd.DataFrame) -> pd.DataFrame:
  merged = fresh
  if path.exists():
    old = pd.read_csv(path)
    old["date"] = pd.to_datetime(old["date"])
    merged = pd.concat([old, fresh], ignore_index=True)
  return (
      merged.drop_duplicates(subset=["date"], keep="last")
      .sort_values("date")
      .reset_index(drop=True)
  )


def incremental_start(
    path: Path, overlap_days: int, default_years: int = 10
) -> datetime:
  """Start of the next fetch: last saved date minus overlap, or full history."""
  if path.exists():
    last = pd.to_datetime(pd.read_csv(path)["date"]).max()
    return last.to_pydatetime().replace(tzinfo=None) - timedelta(
        days=overlap_days
    )
  return datetime.now() - timedelta(days=365 * default_years)
