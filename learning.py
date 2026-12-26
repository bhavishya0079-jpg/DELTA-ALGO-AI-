from datetime import datetime, timezone
import json
from pathlib import Path

STORE = Path(__file__).resolve().parents[1] / "data" / "strategy_versions.json"

def record_evaluation(name, metrics, notes=""):
    STORE.parent.mkdir(parents=True, exist_ok=True)
    records = json.loads(STORE.read_text()) if STORE.exists() else []
    records.append({
        "strategy": name, "version": len([r for r in records if r["strategy"] == name]) + 1,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "metrics": metrics, "notes": notes,
        "status": "research_candidate_not_auto_promoted"
    })
    STORE.write_text(json.dumps(records, indent=2))
    return records[-1]

def list_versions():
    return json.loads(STORE.read_text()) if STORE.exists() else []

def improvement_policy():
    return {
        "mode": "automatic research and version logging",
        "promotion": "disabled until out-of-sample and paper-trading gates pass",
        "guardrails": [
            "no live order execution",
            "no API secrets in frontend or repository",
            "no promotion based on training-set performance alone",
            "retain previous versions and evaluation metrics"
        ]
    }
