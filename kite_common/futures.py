from datetime import date, datetime, timedelta

from kiteconnect import KiteConnect
import pandas as pd

from .config import FRONT_PATH, RAW_DIR

INTERVAL = "15minute"
INITIAL_LOOKBACK_DAYS = 120
OVERLAP_DAYS = 2


def get_active_nifty_futs(client: KiteConnect) -> pd.DataFrame:
  """Returns unexpired NIFTY futures sorted by expiry (front month first)."""
  nfo = pd.DataFrame(client.instruments("NFO"))
  futs = nfo[(nfo["name"] == "NIFTY") & (nfo["instrument_type"] == "FUT")].copy()
  futs["expiry"] = pd.to_datetime(futs["expiry"]).dt.date
  futs = futs[futs["expiry"] >= date.today()]
  return futs.sort_values("expiry").reset_index(drop=True)


def fetch_candles(
    client: KiteConnect, token: int, from_dt: datetime
) -> pd.DataFrame:
  candles = client.historical_data(
      instrument_token=token,
      from_date=from_dt,
      to_date=datetime.now(),
      interval=INTERVAL,
      continuous=False,
      oi=True,
  )
  return pd.DataFrame(candles)


def _read_parquet(path) -> pd.DataFrame:
  if not path.exists():
    return pd.DataFrame()
  df = pd.read_parquet(path)
  df["date"] = pd.to_datetime(df["date"])
  return df


def _merge(old: pd.DataFrame, new: pd.DataFrame) -> pd.DataFrame:
  return (
      pd.concat([old, new], ignore_index=True)
      .drop_duplicates(subset=["date"], keep="last")
      .sort_values("date")
      .reset_index(drop=True)
  )


def sync_contract(client: KiteConnect, row: pd.Series) -> pd.DataFrame:
  """Incrementally downloads candles for one contract into RAW_DIR."""
  symbol = row["tradingsymbol"]
  path = RAW_DIR / f"{symbol}.parquet"
  existing = _read_parquet(path)

  if existing.empty:
    from_dt = datetime.now() - timedelta(days=INITIAL_LOOKBACK_DAYS)
  else:
    from_dt = existing["date"].max().to_pydatetime() - timedelta(
        days=OVERLAP_DAYS
    )

  fresh = fetch_candles(client, int(row["instrument_token"]), from_dt)
  if fresh.empty:
    return existing

  fresh["date"] = pd.to_datetime(fresh["date"])
  fresh["tradingsymbol"] = symbol
  fresh["expiry"] = pd.Timestamp(row["expiry"])

  merged = _merge(existing, fresh)
  merged.to_parquet(path, index=False)
  return merged


def update_front_series(front_df: pd.DataFrame) -> pd.DataFrame:
  """Appends the front-month data to the stitched continuous series."""
  stitched = _merge(_read_parquet(FRONT_PATH), front_df)
  stitched.to_parquet(FRONT_PATH, index=False)
  return stitched
