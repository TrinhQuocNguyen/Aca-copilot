import json
import os
import bcrypt
from datetime import datetime
from config import USERS_FILE, UPLOAD_DIR, OUTPUT_DIR


def _load_users() -> dict:
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_users(users: dict) -> None:
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)


def authenticate(username: str, password: str) -> dict | None:
    """
    Verify username/password. Returns user data dict on success, None on failure.
    """
    if not username or not password:
        return None

    users = _load_users()
    user = users.get(username.strip().lower())
    if user is None:
        return None

    stored_hash = user.get("password_hash", "")
    try:
        match = bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("utf-8"))
    except Exception:
        return None

    if not match:
        return None

    # Ensure per-user directories exist
    os.makedirs(os.path.join(UPLOAD_DIR, username), exist_ok=True)
    os.makedirs(os.path.join(OUTPUT_DIR, username), exist_ok=True)

    return {
        "username": username,
        "full_name": user.get("full_name", username),
        "role": user.get("role", "Researcher"),
        "department": user.get("department", ""),
        "university": user.get("university", ""),
        "tokens_used": user.get("tokens_used", 0),
        "papers_generated": user.get("papers_generated", 0),
        "files_uploaded": user.get("files_uploaded", 0),
        "words_written": user.get("words_written", 0),
        "created_at": user.get("created_at", ""),
    }


def get_user(username: str) -> dict | None:
    """Fetch current user data (refreshed from disk)."""
    users = _load_users()
    user = users.get(username)
    if user is None:
        return None
    return {
        "username": username,
        "full_name": user.get("full_name", username),
        "role": user.get("role", "Researcher"),
        "department": user.get("department", ""),
        "university": user.get("university", ""),
        "tokens_used": user.get("tokens_used", 0),
        "papers_generated": user.get("papers_generated", 0),
        "files_uploaded": user.get("files_uploaded", 0),
        "words_written": user.get("words_written", 0),
        "created_at": user.get("created_at", ""),
    }


def update_usage(username: str, tokens: int, words: int, new_paper: bool = False) -> None:
    """Increment usage counters for a user."""
    users = _load_users()
    if username not in users:
        return
    users[username]["tokens_used"] = users[username].get("tokens_used", 0) + tokens
    users[username]["words_written"] = users[username].get("words_written", 0) + words
    if new_paper:
        users[username]["papers_generated"] = users[username].get("papers_generated", 0) + 1
    _save_users(users)


def increment_file_count(username: str) -> None:
    """Increment uploaded file counter for a user."""
    users = _load_users()
    if username not in users:
        return
    users[username]["files_uploaded"] = users[username].get("files_uploaded", 0) + 1
    _save_users(users)


def get_initials(full_name: str) -> str:
    """Return up to 2 uppercase initials from a full name."""
    parts = full_name.strip().split()
    if len(parts) >= 2:
        return (parts[0][0] + parts[-1][0]).upper()
    if parts:
        return parts[0][:2].upper()
    return "??"


def get_avatar_color(username: str) -> str:
    """Return a deterministic color class based on the username."""
    colors = ["#667eea", "#f093fb", "#4facfe", "#43e97b", "#fa709a", "#fee140", "#a18cd1"]
    idx = sum(ord(c) for c in username) % len(colors)
    return colors[idx]
