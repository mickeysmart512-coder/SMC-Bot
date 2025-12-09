# utils.py
import pandas as pd
import numpy as np
from datetime import datetime

def resample_ticks_to_ohlc(ticks_df, timeframe='5min'):
    """Convert raw tick data to proper OHLC candles"""
    ohlc = ticks_df['quote'].resample(timeframe).ohlc()
    ohlc['volume'] = ticks_df['volume'].resample(timeframe).sum()
    return ohlc.dropna()

def print_banner(text):
    print("\n" + "="*60)
    print(f"          {text}")
    print("="*60 + "\n")

def calculate_win_rate(trades):
    if not trades:
        return 0
    wins = len([t for t in trades if t.get('profit', 0) > 0]
    return round((wins / len(trades)) * 100, 2)

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")