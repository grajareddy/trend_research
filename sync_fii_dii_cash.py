from pathlib import Path
import pandas as pd
from nsepython import nse_fiidii

OUT_CSV = Path("nifty_data/fii_dii_cash_daily.csv")


def fetch_cash_row() -> dict:
    raw = nse_fiidii(mode="pandas").copy()
    raw.columns = [c.strip() for c in raw.columns]

    trade_date = pd.to_datetime(raw["date"].iloc[0], dayfirst=True).date().isoformat()
    row = {"trade_date": trade_date}

    for _, r in raw.iterrows():
        cat = str(r["category"]).upper()
        prefix = "fii" if ("FII" in cat or "FPI" in cat) else "dii" if "DII" in cat else None
        if prefix is None:
            continue
        row[f"{prefix}_cash_buy_cr"] = float(str(r["buyValue"]).replace(",", ""))
        row[f"{prefix}_cash_sell_cr"] = float(str(r["sellValue"]).replace(",", ""))
        row[f"{prefix}_cash_net_cr"] = float(str(r["netValue"]).replace(",", ""))

    required = {
        "fii_cash_buy_cr", "fii_cash_sell_cr", "fii_cash_net_cr",
        "dii_cash_buy_cr", "dii_cash_sell_cr", "dii_cash_net_cr",
    }
    if not required.issubset(row):
        raise ValueError(f"Unexpected payload columns/categories: {raw.to_dict('records')}")
    return row


def sync_today() -> None:
    row = fetch_cash_row()
    new_df = pd.DataFrame([row])

    if OUT_CSV.exists():
        df = pd.read_csv(OUT_CSV)
        df = df[df["trade_date"] != row["trade_date"]]
        df = pd.concat([df, new_df], ignore_index=True)
    else:
        df = new_df

    df = df.sort_values("trade_date").reset_index(drop=True)
    df.to_csv(OUT_CSV, index=False)
    print(f"Saved {row['trade_date']} -> {OUT_CSV}")


if __name__ == "__main__":
    sync_today()
