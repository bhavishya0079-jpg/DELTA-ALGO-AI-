from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from .config import CORS_ALLOWED_ORIGINS, DEFAULT_SYMBOL
from . import delta
from .signals import make_signal
from .backtest import run_backtest
from .learning import list_versions, improvement_policy, record_evaluation

app = FastAPI(title="Delta Algo AI API", version="0.1.0",
              description="Research and paper-signal API. No order execution routes.")
app.add_middleware(CORSMiddleware, allow_origins=CORS_ALLOWED_ORIGINS,
                   allow_credentials=False, allow_methods=["GET","POST"],
                   allow_headers=["*"])

def normalize_candles(payload):
    # Delta commonly returns a list of candle objects; tolerate wrapped results.
    rows = payload.get("result", payload) if isinstance(payload, dict) else payload
    if isinstance(rows, dict) and "candles" in rows:
        rows = rows["candles"]
    if not isinstance(rows, list):
        raise ValueError("Unexpected candle response shape")
    normalized = []
    for r in rows:
        if isinstance(r, dict):
            normalized.append({
                "time": r.get("time", r.get("t")),
                "open": r.get("open", r.get("o")),
                "high": r.get("high", r.get("h")),
                "low": r.get("low", r.get("l")),
                "close": r.get("close", r.get("c")),
                "volume": r.get("volume", r.get("v", 0))
            })
    df = pd.DataFrame(normalized)
    if df.empty or not {"open","high","low","close"}.issubset(df.columns):
        raise ValueError("No usable candles returned. Verify current Delta response schema.")
    return df.sort_values("time" if "time" in df.columns else "close").reset_index(drop=True)

@app.get("/api/health")
def health():
    return {"status":"ok","mode":"research_and_paper_only","order_execution":False}

@app.get("/api/products")
def get_products():
    try:
        return delta.products()
    except Exception as e:
        raise HTTPException(502, str(e))

@app.get("/api/ticker/{symbol}")
def get_ticker(symbol: str):
    try:
        return delta.ticker(symbol)
    except Exception as e:
        raise HTTPException(502, str(e))

@app.get("/api/candles")
def get_candles(symbol: str = DEFAULT_SYMBOL,
                resolution: str = "5",
                start: int = Query(...),
                end: int = Query(...)):
    if end <= start:
        raise HTTPException(400, "end must be after start")
    try:
        payload = delta.candles(symbol, resolution, start, end)
        df = normalize_candles(payload)
        return {"symbol":symbol.upper(),"resolution":resolution,
                "candles":df.where(pd.notnull(df), None).to_dict(orient="records")}
    except Exception as e:
        raise HTTPException(502, str(e))

@app.get("/api/analyze")
def analyze(symbol: str = DEFAULT_SYMBOL, resolution: str = "5",
            lookback_hours: int = 168):
    import time
    end = int(time.time())
    # fetch a bounded window; API returns at most 2,000 candles per request.
    start = end - lookback_hours*3600
    try:
        raw = delta.candles(symbol, resolution, start, end)
        df = normalize_candles(raw)
        sig = make_signal(df, symbol.upper(), resolution)
        return {"signal":sig,"candles_received":len(df)}
    except Exception as e:
        raise HTTPException(502, str(e))

@app.post("/api/backtest")
def backtest(body: dict):
    try:
        symbol = str(body.get("symbol", DEFAULT_SYMBOL)).upper()
        resolution = str(body.get("resolution", "15"))
        start, end = int(body["start"]), int(body["end"])
        raw = delta.candles(symbol, resolution, start, end)
        df = normalize_candles(raw)
        result = run_backtest(df, float(body.get("fee_bps",5)),
                              float(body.get("slippage_bps",2)))
        record_evaluation("consensus-v0", result, "Initial simplified backtest")
        return result
    except KeyError:
        raise HTTPException(400, "start and end Unix timestamps are required")
    except Exception as e:
        raise HTTPException(502, str(e))

@app.get("/api/learning")
def learning():
    return {"policy":improvement_policy(),"versions":list_versions()}
