import os
from pathlib import Path

from dotenv import load_dotenv
from kiteconnect import KiteConnect

ENV_PATH = Path(".env")
DATA_DIR = Path("nifty_data")
RAW_DIR = DATA_DIR / "futures_raw"
FRONT_PATH = DATA_DIR / "futures_front_15m.parquet"
SPOT_15M_PATH = DATA_DIR / "nifty_15m_ohlc.csv"
SPOT_DAILY_PATH = DATA_DIR / "nifty_daily_ohlc.csv"
SPOT_WEEKLY_PATH = DATA_DIR / "nifty_weekly_ohlc.csv"
SPOT_MONTHLY_PATH = DATA_DIR / "nifty_monthly_ohlc.csv"
SPOT_WEEKLY_KITE_PATH = DATA_DIR / "nifty_weekly_ohlc_kite.csv"
DAILY_INDICATORS_PATH = DATA_DIR / "nifty_daily_fut_indicators.csv"


def get_api_credentials() -> tuple[str, str]:
  load_dotenv(ENV_PATH)
  return os.environ["KITE_API_KEY"], os.environ["KITE_API_SECRET"]


def get_client() -> KiteConnect:
  """Returns a KiteConnect client authenticated with the saved access token."""
  load_dotenv(ENV_PATH)
  client = KiteConnect(api_key=os.environ["KITE_API_KEY"])
  client.set_access_token(os.environ["KITE_ACCESS_TOKEN"])
  return client
