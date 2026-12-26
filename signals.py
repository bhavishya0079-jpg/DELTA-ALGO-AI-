from .indicators import enrich
from .strategies import evaluate

def make_signal(df, symbol, timeframe, min_votes=5):
    if len(df) < 60:
        return {"symbol": symbol, "timeframe": timeframe, "side": "WAIT",
                "reason": "Insufficient candle history"}
    d = enrich(df)
    result = evaluate(df)
    votes = result["votes"]
    longs = sum(v["side"] == "LONG" for v in votes)
    shorts = sum(v["side"] == "SHORT" for v in votes)
    side = "LONG" if longs >= min_votes and longs > shorts else \
           "SHORT" if shorts >= min_votes and shorts > longs else "WAIT"
    last = d.iloc[-1]
    price, vol = float(last.close), float(last.atr) if last.atr == last.atr else 0.0
    if side == "WAIT" or vol <= 0:
        return {"symbol": symbol, "timeframe": timeframe, "side": "WAIT",
                "long_votes": longs, "short_votes": shorts,
                "reason": "High-quality confirmation threshold not met",
                "strategy_votes": votes}
    # Illustrative volatility-based levels. Contract tick size/multiplier and mark-price checks
    # must be added before any real-money use.
    risk = 1.5 * vol
    if side == "LONG":
        entry, sl = price, price-risk
        targets = [price+risk, price+2*risk, price+3*risk]
    else:
        entry, sl = price, price+risk
        targets = [price-risk, price-2*risk, price-3*risk]
    return {"symbol": symbol, "timeframe": timeframe, "side": side,
            "entry": round(entry, 8), "stop_loss": round(sl, 8),
            "targets": [round(t,8) for t in targets],
            "risk_reward": ["1:1", "1:2", "1:3"],
            "atr": round(vol,8), "long_votes": longs, "short_votes": shorts,
            "reason": "Consensus threshold met; paper signal only",
            "strategy_votes": votes}
