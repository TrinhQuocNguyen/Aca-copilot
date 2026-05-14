import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from auth import get_initials, get_avatar_color
from config import MONTHLY_TOKEN_LIMIT


# ---------------------------------------------------------------------------
# HTML Component Builders
# ---------------------------------------------------------------------------

def avatar_html(full_name: str, username: str, size: str = "normal") -> str:
    initials = get_initials(full_name)
    color = get_avatar_color(username)
    css_class = "user-avatar-large" if size == "large" else "user-avatar"
    return f"""
    <div class="{css_class}" style="background: {color}; margin: 0 auto 8px auto;">
        {initials}
    </div>
    """


def sidebar_user_html(user: dict) -> str:
    if not user:
        return ""
    tokens_used = user.get("tokens_used", 0)
    pct = min(100, round(tokens_used / MONTHLY_TOKEN_LIMIT * 100))
    bar_color = "#667eea" if pct < 70 else ("#f59e0b" if pct < 90 else "#ef4444")

    return f"""
    <div class="sidebar-user-info">
        {avatar_html(user.get('full_name', ''), user.get('username', ''), 'large')}
        <div class="sidebar-name">{user.get('full_name', 'User')}</div>
        <div class="sidebar-role">{user.get('role', 'Researcher')}</div>
        <div class="sidebar-dept" style="margin-top:4px;">{user.get('department', '')}</div>
        <div class="sidebar-dept">{user.get('university', '')}</div>

        <div class="token-progress-container" style="margin-top:16px;">
            <div class="token-label">
                <span>Tokens Used</span>
                <span>{tokens_used:,} / {MONTHLY_TOKEN_LIMIT:,}</span>
            </div>
            <div class="token-bar-bg">
                <div class="token-bar-fill" style="width:{pct}%; background:{bar_color};"></div>
            </div>
            <div style="font-size:10px; color:#6b7280; text-align:right; margin-top:4px;">
                {pct}% of monthly limit
            </div>
        </div>
    </div>
    """


def stat_card_html(value: str, label: str, icon: str, color: str = "blue") -> str:
    return f"""
    <div class="stat-card {color}">
        <div class="stat-icon">{icon}</div>
        <div class="stat-value">{value}</div>
        <div class="stat-label">{label}</div>
    </div>
    """


def stats_row_html(user: dict) -> str:
    papers = user.get("papers_generated", 0)
    words = user.get("words_written", 0)
    tokens = user.get("tokens_used", 0)
    files = user.get("files_uploaded", 0)

    words_fmt = f"{words / 1000:.1f}K" if words >= 1000 else str(words)
    tokens_fmt = f"{tokens / 1000:.1f}K" if tokens >= 1000 else str(tokens)

    return f"""
    <div style="display:grid; grid-template-columns:repeat(4,1fr); gap:16px; margin-bottom:24px;">
        {stat_card_html(str(papers), "Papers Generated", "📄", "blue")}
        {stat_card_html(words_fmt, "Words Written", "✍️", "purple")}
        {stat_card_html(tokens_fmt, "Tokens Used", "⚡", "green")}
        {stat_card_html(str(files), "Files Uploaded", "📁", "gold")}
    </div>
    """


def paper_card_html(paper: dict) -> str:
    return f"""
    <div class="paper-card" style="margin-bottom:12px;">
        <div class="paper-card-type">{paper.get('type','Research Article')}</div>
        <div class="paper-card-title">{paper.get('title','Untitled Paper')}</div>
        <div class="paper-card-meta">
            <span>📅 {paper.get('modified','')}</span>
            <span>📝 {paper.get('word_count',0):,} words</span>
            <span>💾 {paper.get('size_kb',0)} KB</span>
        </div>
    </div>
    """


def activity_item_html(event: dict) -> str:
    import datetime
    try:
        ts = datetime.datetime.fromisoformat(event.get("timestamp", ""))
        time_str = ts.strftime("%b %d, %H:%M")
    except Exception:
        time_str = event.get("timestamp", "")[:16]

    if event.get("type") == "generation":
        icon = "📝"
        css = "gen"
        desc = f"Generated paper — {event.get('words', 0):,} words, {event.get('tokens', 0):,} tokens"
    else:
        icon = "📁"
        css = "upload"
        desc = f"Uploaded file: {event.get('filename', 'unknown')}"

    return f"""
    <div class="activity-item">
        <div class="activity-icon {css}">{icon}</div>
        <div style="flex:1;">
            <div style="font-size:13px; color:#e2e8f0;">{desc}</div>
            <div style="font-size:11px; color:#6b7280;">{time_str}</div>
        </div>
    </div>
    """


def section_nav_html(sections: list) -> str:
    items = "".join(
        f'<span class="section-nav-item">{s}</span>' for s in sections
    )
    return f'<div class="section-nav">{items}</div>'


def word_count_badge_html(word_count: int, reading_time: str) -> str:
    return f"""
    <div style="display:flex; gap:12px; align-items:center; margin-bottom:8px;">
        <span class="word-count-badge">📝 {word_count:,} words</span>
        <span class="word-count-badge">⏱️ {reading_time}</span>
    </div>
    """


def file_type_badge(file_type: str) -> str:
    colors = {
        "pdf": "#ef4444", "docx": "#3b82f6", "txt": "#6b7280",
        "xlsx": "#10b981", "csv": "#f59e0b",
    }
    color = colors.get(file_type.lower(), "#94a3b8")
    return f"""
    <span style="
        background: {color}22; color: {color};
        border: 1px solid {color}55;
        padding: 2px 8px; border-radius: 20px;
        font-size: 11px; font-weight: 700;
        text-transform: uppercase;
    ">{file_type}</span>
    """


def section_header_html(title: str, subtitle: str = "") -> str:
    sub = f'<div style="color:#94a3b8; font-size:13px; margin-top:4px;">{subtitle}</div>' if subtitle else ""
    return f"""
    <div style="margin-bottom:20px; padding-bottom:16px; border-bottom:1px solid #2d3561;">
        <div style="font-size:20px; font-weight:800; color:#e2e8f0;">{title}</div>
        {sub}
    </div>
    """


def success_html(message: str) -> str:
    return f"""
    <div style="
        background:rgba(67,233,123,0.1); border:1px solid rgba(67,233,123,0.3);
        color:#6ee7b7; padding:12px 16px; border-radius:10px;
        font-size:13px; display:flex; align-items:center; gap:8px;">
        ✅ {message}
    </div>
    """


def error_html(message: str) -> str:
    return f"""
    <div style="
        background:rgba(239,68,68,0.1); border:1px solid rgba(239,68,68,0.3);
        color:#fca5a5; padding:12px 16px; border-radius:10px;
        font-size:13px; display:flex; align-items:center; gap:8px;">
        ⚠️ {message}
    </div>
    """


def info_html(message: str) -> str:
    return f"""
    <div style="
        background:rgba(102,126,234,0.1); border:1px solid rgba(102,126,234,0.3);
        color:#a5b4fc; padding:12px 16px; border-radius:10px;
        font-size:13px; display:flex; align-items:center; gap:8px;">
        ℹ️ {message}
    </div>
    """


def empty_state_html(icon: str, title: str, subtitle: str = "") -> str:
    sub = f'<div style="color:#6b7280; font-size:13px; margin-top:6px;">{subtitle}</div>' if subtitle else ""
    return f"""
    <div style="text-align:center; padding:60px 20px; color:#4b5563;">
        <div style="font-size:48px; margin-bottom:12px;">{icon}</div>
        <div style="font-size:16px; font-weight:700; color:#94a3b8;">{title}</div>
        {sub}
    </div>
    """
