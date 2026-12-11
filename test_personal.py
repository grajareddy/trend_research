from datetime import datetime, timedelta

from kiteconnect.exceptions import KiteException

from kite_common.config import get_client
from kite_common.futures import get_active_nifty_futs, fetch_candles


def main() -> None:
  kite = get_client()

  profile = kite.profile()
  print(f"Logged in: {profile['user_name']} ({profile['user_id']})")
  print(f"Holdings count: {len(kite.holdings())}")

  front = get_active_nifty_futs(kite).iloc[0]
  print(
      f"Front NIFTY future: {front['tradingsymbol']} | "
      f"token={front['instrument_token']} | expiry={front['expiry']}"
  )

  try:
    candles = fetch_candles(
        kite, int(front["instrument_token"]), datetime.now() - timedelta(days=2)
    )
    print(f"Fetched {len(candles)} candles (Connect active)")
  except KiteException as exc:
    print(f"Expected block on Personal plan: {exc}")


if __name__ == "__main__":
  main()
