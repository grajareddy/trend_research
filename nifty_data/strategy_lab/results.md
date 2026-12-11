# Strategy lab results

Train 2017-01-01..2022-12-31 · Test 2023-01-01..2099-12-31 · cost 0.0 pts/trade

Parameter choice (train only): highest expectancy among combos with win % >= 80.0 and >= 30 trades; if none reach that, highest win % among combos with positive expectancy.


## ORB-trend (intraday)

INTRADAY. C1 breakout only in the direction of the daily trend; target = k_tgt x C1 range; stop = opposite C1.

Chosen params: `{'k_tgt': 0.25, 'max_k': 3, 'filt': 'sma'}`

| Period | Trades | Win % | Avg win | Avg loss | Exp/trade | Total pts | PF | Max DD | Worst | Max losing streak |
|---|---|---|---|---|---|---|---|---|---|---|
| Train | 272 | **83%** | +13 | -61 | +0.2 | +52 | 1.02 | 347 | -255 | 2 |
| **Test (unseen)** | 184 | **77%** | +20 | -102 | -8.4 | -1542 | 0.65 | 1608 | -229 | 2 |

Highest win % seen in train grid: 83% with `{'k_tgt': 0.25, 'max_k': 3, 'filt': 'sma'}` (exp +0.2 pts/trade, 272 trades)


## Trap fade (intraday)

INTRADAY. A candle wicks beyond C1H/C1L but CLOSES back inside -> fade it.
Stop = that candle's extreme; target = k_tgt x risk.

Chosen params: `{'k_tgt': 1.0, 'max_k': 7, 'filt': 'none'}`

| Period | Trades | Win % | Avg win | Avg loss | Exp/trade | Total pts | PF | Max DD | Worst | Max losing streak |
|---|---|---|---|---|---|---|---|---|---|---|
| Train | 582 | **48%** | +23 | -20 | +0.6 | +351 | 1.06 | 653 | -103 | 7 |
| **Test (unseen)** | 423 | **43%** | +35 | -32 | -2.5 | -1056 | 0.86 | 1413 | -124 | 13 |

Highest win % seen in train grid: 61% with `{'k_tgt': 0.5, 'max_k': 4, 'filt': 'none'}` (exp -0.2 pts/trade, 557 trades)


## Gap fill (intraday)

INTRADAY. Gap >= gap_pct; if C1 closes AGAINST the gap, fade toward previous close.
Entry C1 close, stop = C1 extreme, target = fill x distance to prev close.

Chosen params: `{'gap_pct': 0.8, 'fill': 0.3, 'filt': 'trend'}`

| Period | Trades | Win % | Avg win | Avg loss | Exp/trade | Total pts | PF | Max DD | Worst | Max losing streak |
|---|---|---|---|---|---|---|---|---|---|---|
| Train | 69 | **68%** | +38 | -58 | +7.3 | +502 | 1.39 | 584 | -207 | 5 |
| **Test (unseen)** | 19 | **53%** | +61 | -69 | -0.8 | -15 | 0.98 | 412 | -137 | 3 |

Highest win % seen in train grid: 68% with `{'gap_pct': 0.8, 'fill': 0.3, 'filt': 'trend'}` (exp +7.3 pts/trade, 69 trades)


## RSI(2) pullback (positional)

POSITIONAL (long only). Close > SMA200 and RSI(2) < thr -> buy next open.
Exit when close > SMA5 (or first up close); hard stop atr_stop x ATR14; time stop max_days.

Chosen params: `{'thr': 10, 'atr_stop': 1.5, 'max_days': 5, 'exit_rule': 'sma5'}`

| Period | Trades | Win % | Avg win | Avg loss | Exp/trade | Total pts | PF | Max DD | Worst | Max losing streak |
|---|---|---|---|---|---|---|---|---|---|---|
| Train | 60 | **57%** | +200 | -254 | +3.3 | +195 | 1.03 | 1321 | -646 | 3 |
| **Test (unseen)** | 36 | **69%** | +250 | -271 | +90.5 | +3259 | 2.09 | 668 | -450 | 2 |

Highest win % seen in train grid: 63% with `{'thr': 25, 'atr_stop': 3.0, 'max_days': 10, 'exit_rule': 'sma5'}` (exp -22.7 pts/trade, 89 trades)


## N down days (positional)

POSITIONAL (long only). n_down consecutive lower closes while above SMA200 (or supertrend up)
-> buy next open; exit after the first up close; hard ATR stop; time stop.

Chosen params: `{'n_down': 2, 'atr_stop': 2.0, 'max_days': 5, 'filt': 'st'}`

| Period | Trades | Win % | Avg win | Avg loss | Exp/trade | Total pts | PF | Max DD | Worst | Max losing streak |
|---|---|---|---|---|---|---|---|---|---|---|
| Train | 82 | **63%** | +81 | -221 | -29.3 | -2407 | 0.64 | 3003 | -504 | 3 |
| **Test (unseen)** | 60 | **53%** | +172 | -224 | -12.6 | -754 | 0.88 | 2441 | -673 | 6 |

Highest win % seen in train grid: 63% with `{'n_down': 2, 'atr_stop': 2.0, 'max_days': 5, 'filt': 'st'}` (exp -29.3 pts/trade, 82 trades)


## Bollinger dip (positional)

POSITIONAL (long only). Close below lower Bollinger band (%b < pctb) in an uptrend
-> buy next open; exit when close > 20-day mid band or first up close; hard ATR stop.

Chosen params: `{'pctb': 0.1, 'atr_stop': 3.0, 'max_days': 5, 'filt': 'sma200'}`

| Period | Trades | Win % | Avg win | Avg loss | Exp/trade | Total pts | PF | Max DD | Worst | Max losing streak |
|---|---|---|---|---|---|---|---|---|---|---|
| Train | 33 | **64%** | +170 | -185 | +41.2 | +1359 | 1.61 | 746 | -458 | 3 |
| **Test (unseen)** | 22 | **82%** | +158 | -191 | +94.3 | +2075 | 3.72 | 334 | -334 | 1 |

Highest win % seen in train grid: 64% with `{'pctb': 0.1, 'atr_stop': 3.0, 'max_days': 5, 'filt': 'sma200'}` (exp +41.2 pts/trade, 33 trades)


## Summary (test period, unseen data)

| Strategy | Trades | Win % | Avg win | Avg loss | Exp/trade | Total pts | PF | Max DD | Worst | Max losing streak |
|---|---|---|---|---|---|---|---|---|---|---|
| ORB-trend (intraday) | 184 | **77%** | +20 | -102 | -8.4 | -1542 | 0.65 | 1608 | -229 | 2 |
| Trap fade (intraday) | 423 | **43%** | +35 | -32 | -2.5 | -1056 | 0.86 | 1413 | -124 | 13 |
| Gap fill (intraday) | 19 | **53%** | +61 | -69 | -0.8 | -15 | 0.98 | 412 | -137 | 3 |
| RSI(2) pullback (positional) | 36 | **69%** | +250 | -271 | +90.5 | +3259 | 2.09 | 668 | -450 | 2 |
| N down days (positional) | 60 | **53%** | +172 | -224 | -12.6 | -754 | 0.88 | 2441 | -673 | 6 |
| Bollinger dip (positional) | 22 | **82%** | +158 | -191 | +94.3 | +2075 | 3.72 | 334 | -334 | 1 |