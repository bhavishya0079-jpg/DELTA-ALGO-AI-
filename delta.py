import requests
from .config import DELTA_BASE_URL, USER_AGENT

class DeltaPublicAPIError(RuntimeError):
    pass

def _get(path: str, params=None):
    url = f"{DELTA_BASE_URL}{path}"
    try:
        response = requests.get(
            url, params=params, timeout=15,
            headers={"User-Agent": USER_AGENT}
        )
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise DeltaPublicAPIError(f"Delta public API request failed: {exc}") from exc
    except ValueError as exc:
        raise DeltaPublicAPIError("Delta returned invalid JSON") from exc

    if isinstance(payload, dict) and payload.get("success") is False:
        raise DeltaPublicAPIError(str(payload.get("error", "Delta API error")))
    return payload.get("result", payload) if isinstance(payload, dict) else payload

def products():
    return _get("/v2/products")

def ticker(symbol: str):
    return _get(f"/v2/tickers/{symbol.upper()}")

def candles(symbol: str, resolution: str, start: int, end: int):
    resolution = str(resolution).strip()
    if resolution.isdigit():
        resolution = resolution + "m"

    return _get("/v2/history/candles", {
        "resolution": resolution,
        "symbol": symbol.upper(),
        "start": int(start),
        "end": int(end)
    })
