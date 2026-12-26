from .indicators import enrich

STRATEGY_NAMES = [
    "EMA Crossover", "RSI + MACD", "Bollinger Reversion",
    "Supertrend-style ATR Trend", "VWAP Position", "Breakout",
    "Volume Confirmation", "Price Action", "Market Structure",
    "Multi-Timeframe Hybrid"
]

def evaluate(df):
    d = enrich(df)
    if len(d) < 60:
        return {"votes": [], "message": "At least 60 candles are required."}
    x, p = d.iloc[-1], d.iloc[-2]
    votes = []

    def add(name, side, reason):
        votes.append({"strategy": name, "side": side, "reason": reason})

    add("EMA Crossover",
        "LONG" if x.ema9 > x.ema21 > x.ema50 else "SHORT" if x.ema9 < x.ema21 < x.ema50 else "WAIT",
        "EMA 9/21/50 alignment")
    add("RSI + MACD",
        "LONG" if x.rsi > 52 and x.macd_hist > 0 else "SHORT" if x.rsi < 48 and x.macd_hist < 0 else "WAIT",
        "RSI momentum with MACD histogram")
    add("Bollinger Reversion",
        "LONG" if x.close < x.bb_lower and x.rsi < 35 else "SHORT" if x.close > x.bb_upper and x.rsi > 65 else "WAIT",
        "Band excursion plus RSI extreme")
    add("Supertrend-style ATR Trend",
        "LONG" if x.close > x.ema21 and x.close > p.close and x.atr > 0 else "SHORT" if x.close < x.ema21 and x.close < p.close and x.atr > 0 else "WAIT",
        "EMA trend and ATR volatility proxy; not a canonical Supertrend")
    add("VWAP Position",
        "LONG" if x.close > x.vwap and x.vwap > 0 else "SHORT" if x.close < x.vwap and x.vwap > 0 else "WAIT",
        "Close relative to cumulative VWAP")
    prior = d.iloc[-21:-1]
    add("Breakout",
        "LONG" if x.close > prior.high.max() else "SHORT" if x.close < prior.low.min() else "WAIT",
        "20-candle close breakout")
    vol_ok = x.volume > x.vol_sma20 if x.vol_sma20 == x.vol_sma20 else False
    add("Volume Confirmation",
        "LONG" if vol_ok and x.close > p.close else "SHORT" if vol_ok and x.close < p.close else "WAIT",
        "Volume above 20-candle average and candle direction")
    body = x.close - x.open
    rng = max(float(x.high - x.low), 1e-12)
    add("Price Action",
        "LONG" if body/rng > 0.65 and x.close > p.high else "SHORT" if body/rng < -0.65 and x.close < p.low else "WAIT",
        "Strong candle body with prior-candle break")
    recent = d.iloc[-6:]
    higher_high = recent.high.iloc[-1] > recent.high.iloc[:-1].max()
    lower_low = recent.low.iloc[-1] < recent.low.iloc[:-1].min()
    add("Market Structure", "LONG" if higher_high else "SHORT" if lower_low else "WAIT",
        "Short lookback structure break")
    long_count = sum(v["side"] == "LONG" for v in votes)
    short_count = sum(v["side"] == "SHORT" for v in votes)
    add("Multi-Timeframe Hybrid",
        "LONG" if long_count >= 4 and x.close > x.ema50 else
        "SHORT" if short_count >= 4 and x.close < x.ema50 else "WAIT",
        "Single-timeframe hybrid proxy; true MTF confirmation is a later integration")
    return {"votes": votes, "long_votes": long_count, "short_votes": short_count}
