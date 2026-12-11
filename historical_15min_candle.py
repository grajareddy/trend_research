from kite_common.config import DATA_DIR, RAW_DIR, get_client
from kite_common.futures import (
    get_active_nifty_futs,
    sync_contract,
    update_front_series,
)


def main() -> None:
  RAW_DIR.mkdir(parents=True, exist_ok=True)
  kite = get_client()
  futs = get_active_nifty_futs(kite)

  # Sync front + next month so expiry-week volume/OI handoff is captured
  front_df = sync_contract(kite, futs.iloc[0])
  if len(futs) > 1:
    sync_contract(kite, futs.iloc[1])

  stitched = update_front_series(front_df)
  print(
      f"Front contract: {futs.iloc[0]['tradingsymbol']} | rows={len(stitched)}"
  )


if __name__ == "__main__":
  main()
