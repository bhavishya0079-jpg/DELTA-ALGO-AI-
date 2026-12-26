import pandas as pd
from .indicators import enrich
from .strategies import evaluate

def run_backtest(df, fee_bps=5, slippage_bps=2, min_votes=5):
    if len(df) < 100:
        return {"error": "Backtest requires at least 100 candles."}
    d = enrich(df)
    trades, position = [], None
    costs = (fee_bps + slippage_bps) / 10000.0
    # Conservative simplified close-to-next-close simulation. This is not a full futures
    # fill/mark-price/funding/liquidation simulator.
    for i in range(60, len(d)-1):
        window = df.iloc[:i+1]
        ev = evaluate(window)
        votes = ev["votes"]
        longs = sum(v["side"] == "LONG" for v in votes)
        shorts = sum(v["side"] == "SHORT" for v in votes)
        side = "LONG" if longs >= min_votes and longs > shorts else \
               "SHORT" if shorts >= min_votes and shorts > longs else "WAIT"
        entry = float(d.close.iloc[i+1])
        if position is None and side in ("LONG","SHORT"):
            position = {"side": side, "entry": entry, "index": i+1}
        elif position and (side != position["side"] or i == len(d)-2):
            exit_price = entry
            raw = (exit_price-position["entry"])/position["entry"]
            if position["side"] == "SHORT": raw = -raw
            net = raw - 2*costs
            trades.append({"side":position["side"],"entry":position["entry"],
                           "exit":exit_price,"net_return_pct":net*100,
                           "entry_index":position["index"],"exit_index":i+1})
            position = None
    wins = sum(t["net_return_pct"] > 0 for t in trades)
    gross_profit = sum(t["net_return_pct"] for t in trades if t["net_return_pct"] > 0)
    gross_loss = abs(sum(t["net_return_pct"] for t in trades if t["net_return_pct"] < 0))
    equity, peak, max_dd = 1.0, 1.0, 0.0
    for t in trades:
        equity *= 1 + t["net_return_pct"]/100
        peak = max(peak, equity)
        max_dd = max(max_dd, (peak-equity)/peak)
    return {"total_trades":len(trades),
            "win_rate_pct":round(100*wins/len(trades),2) if trades else 0,
            "profit_factor":round(gross_profit/gross_loss,3) if gross_loss else None,
            "net_return_pct":round((equity-1)*100,2),
            "max_drawdown_pct":round(max_dd*100,2),
            "assumptions":{"fee_bps_per_side":fee_bps,"slippage_bps_per_side":slippage_bps,
                           "fill_model":"next candle close; simplified"},
            "trades":trades}
