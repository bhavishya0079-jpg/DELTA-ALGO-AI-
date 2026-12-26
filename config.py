import os

DELTA_BASE_URL = os.getenv("DELTA_BASE_URL", "https://api.india.delta.exchange").rstrip("/")
CORS_ALLOWED_ORIGINS = [
    x.strip() for x in os.getenv(
        "CORS_ALLOWED_ORIGINS",
        "http://localhost:8000,http://127.0.0.1:8000"
    ).split(",") if x.strip()
]
DEFAULT_SYMBOL = os.getenv("DEFAULT_SYMBOL", "BTCUSD")
USER_AGENT = "DeltaAlgoAI-Research/0.1"
