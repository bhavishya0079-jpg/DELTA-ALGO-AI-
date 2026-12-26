# API quick reference
- `GET /api/health`
- `GET /api/products`
- `GET /api/ticker/{symbol}`
- `GET /api/candles?symbol=BTCUSD&resolution=5&start=<unix>&end=<unix>`
- `GET /api/analyze?symbol=BTCUSD&resolution=5&lookback_hours=168`
- `POST /api/backtest` JSON: `{"symbol":"BTCUSD","resolution":"15","start":1700000000,"end":1701000000}`
- `GET /api/learning`

There is deliberately no route for placing, editing or cancelling exchange orders.
