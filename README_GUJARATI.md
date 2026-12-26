# DELTA ALGO AI — પ્રારંભિક Project Bundle

આ ZIP માં GitHub Pages માટે Frontend અને અલગ Python Backend નો પ્રારંભિક, ચલાવી શકાય એવો આધાર છે.

## તમારી Final Settings
- Market: Delta Exchange Futures
- Styles: Scalping, Intraday, Swing
- Data: Delta public market data (API key વગર જ્યાં public endpoints પરવાનગી આપે)
- Signals: High-quality filter; શરતો અધૂરી હોય તો WAIT
- Learning: Automatic research/optimization suggestions અને version records
- Real orders: સંપૂર્ણપણે બંધ. આ પ્રોજેક્ટમાં order placement endpoint જ નથી.

## ખૂબ જ મહત્વની મર્યાદા
આ **Phase 1 foundation ZIP** છે, live-profit guarantee કે સંપૂર્ણ validated AI product નથી. Live signals અને backtest results પહેલાં API response formats, product symbols, fees, contract specifications, funding, slippage અને mark-price execution ને વાસ્તવિક રીતે verify કરવું જરૂરી છે. શરૂઆતમાં Paper Trading જ વાપરો.

## Project કેવી રીતે ચલાવવો (Computer/Cloud backend જરૂરી)
GitHub Pages માત્ર `frontend/` serve કરે છે. Backend સતત ચલાવવા માટે Python hosting જરૂરી છે.

### Backend
1. Python 3.11+ install કરો.
2. `backend/` folder માં terminal ખોલો.
3. `pip install -r requirements.txt`
4. `uvicorn app.main:app --host 0.0.0.0 --port 8000`
5. Browser માં `http://localhost:8000/docs` ખોલો.

### Frontend
`frontend/index.html` ને browser માં ખોલી શકાય છે. Backend અલગ domain પર હોય તો `frontend/config.js` માં `API_BASE_URL` બદલો. Production માં CORS_ALLOWED_ORIGINS ને તમારા GitHub Pages URL સુધી મર્યાદિત કરો.

## GitHub Pages
- Repository માં `frontend/` ની ફાઇલો root માં મૂકો અથવા GitHub Pages source folder ને `/frontend` તરીકે configure કરો.
- Backend ને GitHub Pages પર host ન કરો.
- `frontend/config.js` માં deployed backend URL સેટ કરો.

## Included
- Delta public REST connector: products, ticker, historical candles
- Indicator calculations: EMA, RSI, MACD, ATR, Bollinger Bands, VWAP
- 10 rule-based strategy modules (initial heuristic implementations)
- Multi-strategy consensus signal with WAIT default
- Basic candle backtester with fees/slippage assumptions
- Paper-trade ledger (local backend memory; restart પછી reset થાય છે)
- Automatic strategy evaluation/version proposal (not self-modifying live deployment)
- API tests and configuration

## Next mandatory engineering steps
1. Delta API response integration tests with real public data.
2. Historical data pagination and persistent storage.
3. Mark-price / index-price based risk checks and contract multiplier/tick-size handling.
4. Funding fee and liquidation model validation.
5. Out-of-sample + walk-forward validation.
6. Persistent DB, scheduled jobs, monitoring and secure deployment.
7. Browser push / Telegram alerts only after paper-trading verification.

કોઈ Delta API secret, exchange password કે account credential GitHub માં ક્યારેય મૂકશો નહીં.
