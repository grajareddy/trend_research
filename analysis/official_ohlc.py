"""Official NIFTY daily / weekly / monthly OHLC, as written by export_nifty_analysis.py.

Kite's daily bar is the exchange's own day: its close is NSE's official close (a weighted
average of the last 30 minutes), which differs from the last 15-min candle's close on most days.
The analysis scripts take PDH / PDL / previous close and the daily indicators from here, and fall
back to values built from the 15-min file for any day the daily file does not have yet.
"""
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DAILY = os.path.join(ROOT, 'nifty_data', 'nifty_daily_ohlc.csv')
WEEKLY = os.path.join(ROOT, 'nifty_data', 'nifty_weekly_ohlc.csv')
MONTHLY = os.path.join(ROOT, 'nifty_data', 'nifty_monthly_ohlc.csv')


def read_ohlc(path):
    """{YYYY-MM-DD: (open, high, low, close)}; empty (with a warning) if the file is missing."""
    if not os.path.exists(path):
        print(f"(official OHLC file not found: {path}; using values built from 15-min candles)", file=sys.stderr)
        return {}
    with open(path, newline='') as f:
        return {r['date'][:10]: (float(r['open']), float(r['high']), float(r['low']), float(r['close']))
                for r in csv.DictReader(f)}


def read_periods(path):
    """Weekly / monthly rows: list of dicts with date, end, days, open, high, low, close."""
    if not os.path.exists(path):
        return []
    with open(path, newline='') as f:
        return [dict(date=r['date'], end=r['end'], days=int(r['days']), open=float(r['open']),
                     high=float(r['high']), low=float(r['low']), close=float(r['close'])) for r in csv.DictReader(f)]
