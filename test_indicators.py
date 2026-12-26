import pandas as pd
from app.indicators import enrich

def test_indicators_columns():
    df = pd.DataFrame({
        "open":range(100,200), "high":range(102,202),
        "low":range(99,199), "close":range(101,201),
        "volume":[1000]*100
    })
    out = enrich(df)
    for col in ["ema9","ema21","ema50","rsi","macd","atr","bb_upper","vwap"]:
        assert col in out.columns
    assert len(out) == 100
