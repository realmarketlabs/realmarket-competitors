# Snapshot monitor (monitor.py) - Save each run locally and diff it against the previous one.
import json
import os
from datetime import datetime, timezone
from pathlib import Path

TRACKED_FIELDS = ("title", "description", "prices", "headings", "languages", "signals", "pricing_page")


def store_dir(own_key: str) -> Path:
    base = Path(os.getenv("REALMARKET_COMPETITORS_HOME", Path.home() / ".realmarket-competitors"))
    path = base / own_key.replace("/", "_")
    path.mkdir(parents=True, exist_ok=True)
    return path


def load_previous(own_key: str) -> dict | None:
    files = sorted(store_dir(own_key).glob("*.json"))
    return json.loads(files[-1].read_text()) if files else None


def save_snapshot(own_key: str, snapshot: dict) -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = store_dir(own_key) / f"{stamp}.json"
    path.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False))
    return path


def diff_snapshots(prev: dict | None, curr: dict) -> dict:
    if not prev:
        return {"first_run": True}
    p = {c["domain"]: c for c in prev.get("competitors", [])}
    c = {x["domain"]: x for x in curr.get("competitors", [])}
    changes = {}
    for dom in set(p) & set(c):
        fields = {f: {"before": p[dom].get(f), "after": c[dom].get(f)} for f in TRACKED_FIELDS
                  if p[dom].get(f) != c[dom].get(f) and not c[dom].get("error")}
        if fields:
            changes[dom] = fields
    return {
        "first_run": False,
        "previous_run": prev.get("generated_at"),
        "new_competitors": sorted(set(c) - set(p)),
        "gone_competitors": sorted(set(p) - set(c)),
        "changed": changes,
    }
