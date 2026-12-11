import numpy as np
import pandas as pd

BASE_COLUMNS = ["date", "open", "high", "low", "close", "volume", "oi"]


def _wilder(series: pd.Series, period: int) -> pd.Series:
  return series.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()


def _true_range(df: pd.DataFrame) -> pd.Series:
  prev_close = df["close"].shift(1)
  return pd.concat(
      [
          df["high"] - df["low"],
          (df["high"] - prev_close).abs(),
          (df["low"] - prev_close).abs(),
      ],
      axis=1,
  ).max(axis=1)


def add_returns_and_volume(out: pd.DataFrame) -> None:
  out["ret_1d_pct"] = out["close"].pct_change() * 100.0
  out["oi_change"] = out["oi"].diff()
  out["oi_change_pct"] = out["oi"].pct_change() * 100.0
  out["vol_sma_20"] = out["volume"].rolling(20, min_periods=20).mean()
  out["vol_ratio"] = out["volume"] / out["vol_sma_20"].replace(0, np.nan)


def add_emas(out: pd.DataFrame) -> None:
  for span in (20, 50, 200):
    out[f"ema_{span}"] = out["close"].ewm(span=span, adjust=False).mean()


def add_rsi(out: pd.DataFrame) -> None:
  chg = out["close"].diff()
  avg_gain = _wilder(chg.clip(lower=0.0), 14)
  avg_loss = _wilder((-chg).clip(lower=0.0), 14)
  rs = avg_gain / avg_loss.replace(0, np.nan)
  rsi = 100.0 - (100.0 / (1.0 + rs))
  rsi[(avg_loss == 0) & (avg_gain > 0)] = 100.0
  rsi[(avg_gain == 0) & (avg_loss == 0)] = 50.0
  out["rsi_14"] = rsi


def add_macd(out: pd.DataFrame) -> None:
  close = out["close"]
  out["macd"] = (
      close.ewm(span=12, adjust=False).mean()
      - close.ewm(span=26, adjust=False).mean()
  )
  out["macd_signal"] = out["macd"].ewm(span=9, adjust=False).mean()
  out["macd_hist"] = out["macd"] - out["macd_signal"]


def add_atr(out: pd.DataFrame, tr: pd.Series) -> None:
  out["atr_14"] = _wilder(tr, 14)


def add_bollinger(out: pd.DataFrame) -> None:
  close = out["close"]
  mid = close.rolling(20, min_periods=20).mean()
  std = close.rolling(20, min_periods=20).std(ddof=0)
  upper = mid + 2.0 * std
  lower = mid - 2.0 * std
  out["bb_mid_20"] = mid
  out["bb_upper_20"] = upper
  out["bb_lower_20"] = lower
  out["bb_width_20"] = (upper - lower) / mid.replace(0, np.nan)
  out["bb_pct_b"] = (close - lower) / (upper - lower).replace(0, np.nan)


def add_adx(out: pd.DataFrame, tr: pd.Series) -> None:
  up_move = out["high"].diff()
  down_move = -out["low"].diff()
  plus_dm = pd.Series(
      np.where((up_move > down_move) & (up_move > 0), up_move, 0.0),
      index=out.index,
  )
  minus_dm = pd.Series(
      np.where((down_move > up_move) & (down_move > 0), down_move, 0.0),
      index=out.index,
  )
  tr_14 = _wilder(tr, 14).replace(0, np.nan)
  plus_di = 100.0 * _wilder(plus_dm, 14) / tr_14
  minus_di = 100.0 * _wilder(minus_dm, 14) / tr_14
  dx = (
      100.0
      * (plus_di - minus_di).abs()
      / (plus_di + minus_di).replace(0, np.nan)
  )
  out["plus_di_14"] = plus_di
  out["minus_di_14"] = minus_di
  out["adx_14"] = _wilder(dx, 14)


def add_supertrend(
    out: pd.DataFrame, tr: pd.Series, period: int = 10, mult: float = 3.0
) -> None:
  atr = _wilder(tr, period)
  hl2 = (out["high"] + out["low"]) / 2.0
  bu = (hl2 + mult * atr).to_numpy()
  bl = (hl2 - mult * atr).to_numpy()
  c = out["close"].to_numpy()

  n = len(out)
  final_upper = np.full(n, np.nan)
  final_lower = np.full(n, np.nan)
  st_val = np.full(n, np.nan)
  st_dir = np.full(n, np.nan)

  for i in range(n):
    if np.isnan(bu[i]) or np.isnan(bl[i]):
      continue
    if i == 0 or np.isnan(final_upper[i - 1]):
      final_upper[i] = bu[i]
      final_lower[i] = bl[i]
      st_dir[i] = 1.0
      st_val[i] = final_lower[i]
      continue

    final_upper[i] = (
        bu[i]
        if (bu[i] < final_upper[i - 1] or c[i - 1] > final_upper[i - 1])
        else final_upper[i - 1]
    )
    final_lower[i] = (
        bl[i]
        if (bl[i] > final_lower[i - 1] or c[i - 1] < final_lower[i - 1])
        else final_lower[i - 1]
    )

    if st_dir[i - 1] == -1.0 and c[i] > final_upper[i]:
      st_dir[i] = 1.0
    elif st_dir[i - 1] == 1.0 and c[i] < final_lower[i]:
      st_dir[i] = -1.0
    else:
      st_dir[i] = st_dir[i - 1]

    st_val[i] = final_lower[i] if st_dir[i] == 1.0 else final_upper[i]

  out["supertrend_10_3"] = st_val
  out["supertrend_dir"] = st_dir


def add_oi_buildup(out: pd.DataFrame) -> None:
  price_chg = out["close"].diff()
  oi_chg = out["oi_change"]
  out["oi_buildup"] = np.select(
      [
          (price_chg > 0) & (oi_chg > 0),
          (price_chg < 0) & (oi_chg > 0),
          (price_chg > 0) & (oi_chg < 0),
          (price_chg < 0) & (oi_chg < 0),
      ],
      ["long_buildup", "short_buildup", "short_covering", "long_unwinding"],
      default="neutral",
  )


def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
  """Computes all indicators over the full daily futures history."""
  out = df[BASE_COLUMNS].copy()
  tr = _true_range(out)

  add_returns_and_volume(out)
  add_emas(out)
  add_rsi(out)
  add_macd(out)
  add_atr(out, tr)
  add_bollinger(out)
  add_adx(out, tr)
  add_supertrend(out, tr)
  add_oi_buildup(out)
  return out
