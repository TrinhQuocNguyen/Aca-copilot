import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from datetime import datetime, timedelta
from pathlib import Path
from config import USAGE_FILE


def _load_data() -> dict:
    if not os.path.exists(USAGE_FILE):
        return {}
    try:
        with open(USAGE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _save_data(data: dict) -> None:
    with open(USAGE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def record_generation(username: str, tokens: int, words: int) -> None:
    """Record a paper generation event with timestamp."""
    data = _load_data()
    if username not in data:
        data[username] = []
    data[username].append({
        "type": "generation",
        "timestamp": datetime.now().isoformat(),
        "tokens": tokens,
        "words": words,
    })
    _save_data(data)


def record_upload(username: str, filename: str, file_type: str) -> None:
    """Record a file upload event."""
    data = _load_data()
    if username not in data:
        data[username] = []
    data[username].append({
        "type": "upload",
        "timestamp": datetime.now().isoformat(),
        "filename": filename,
        "file_type": file_type,
    })
    _save_data(data)


def get_activity_last_30_days(username: str) -> list:
    """
    Return daily activity counts for the last 30 days.
    Each element: {"date": "YYYY-MM-DD", "papers": int, "uploads": int, "tokens": int}
    """
    data = _load_data()
    events = data.get(username, [])

    today = datetime.now().date()
    activity = {}
    for i in range(30):
        day = (today - timedelta(days=29 - i)).isoformat()
        activity[day] = {"date": day, "papers": 0, "uploads": 0, "tokens": 0}

    for event in events:
        try:
            ts = datetime.fromisoformat(event["timestamp"]).date().isoformat()
            if ts in activity:
                if event["type"] == "generation":
                    activity[ts]["papers"] += 1
                    activity[ts]["tokens"] += event.get("tokens", 0)
                elif event["type"] == "upload":
                    activity[ts]["uploads"] += 1
        except Exception:
            continue

    return list(activity.values())


def get_recent_activity(username: str, limit: int = 10) -> list:
    """Return the N most recent activity events for a user."""
    data = _load_data()
    events = data.get(username, [])
    return sorted(events, key=lambda e: e.get("timestamp", ""), reverse=True)[:limit]


def get_monthly_tokens(username: str) -> int:
    """Return tokens used in the current calendar month."""
    data = _load_data()
    events = data.get(username, [])
    now = datetime.now()
    total = 0
    for event in events:
        try:
            ts = datetime.fromisoformat(event["timestamp"])
            if ts.year == now.year and ts.month == now.month and event["type"] == "generation":
                total += event.get("tokens", 0)
        except Exception:
            continue
    return total
