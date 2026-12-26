import numpy as np
import pandas as pd

def ema(s, period):
    return s.ewm(span=period, adjust=False, min_periods=period).mean()

def rsi(close, period=14):
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/period, adjust=False, min_periods=period).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/period, adjust=False, min_periods=period).mean()
    rs = gain / loss.replace(0, np.nan)
    out = 100 - (100 / (1 + rs))
    return out.fillna(50)

def macd(close, fast=12, slow=26, signal=9):
    line = ema(close, fast) - ema(close, slow)
    sig = line.ewm(span=signal, adjust=False, min_periods=signal).mean()
    return line, sig, line - sig

def atr(df, period=14):
    prev = df["close"].shift(1)
    tr = pd.concat([
        df["high"] - df["low"],
        (df["high"] - prev).abs(),
        (df["low"] - prev).abs()
    ], axis=1).max(axis=1)
    return tr.ewm(alpha=1/period, adjust=False, min_periods=period).mean()

def bollinger(close, period=20, std=2):
    mid = close.rolling(period).mean()
    dev = close.rolling(period).std(ddof=0)
    return mid, mid + std * dev, mid - std * dev

def vwap(df):
    typical = (df["high"] + df["low"] + df["close"]) / 3
    vol = df["volume"].fillna(0)
    cumulative_vol = vol.cumsum().replace(0, np.nan)
    return (typical * vol).cumsum() / cumulative_vol

def enrich(df):
    d = df.copy()
    for c in ["open", "high", "low", "close", "volume"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d = d.dropna(subset=["open","high","low","close"]).reset_index(drop=True)
    d["ema9"], d["ema21"], d["ema50"] = ema(d.close,9), ema(d.close,21), ema(d.close,50)
    d["rsi"] = rsi(d.close)
    d["macd"], d["macd_signal"], d["macd_hist"] = macd(d.close)
    d["atr"] = atr(d)
    d["bb_mid"], d["bb_upper"], d["bb_lower"] = bollinger(d.close)
    d["vwap"] = vwap(d)
    d["vol_sma20"] = d.volume.rolling(20).mean()
    return d
