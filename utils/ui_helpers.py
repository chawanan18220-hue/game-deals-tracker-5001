"""Shared UI helpers and cached SQL/NoSQL loaders for Streamlit pages."""

import re
from typing import Any

import streamlit as st

from utils.db import get_automation_logs, get_deals, get_giveaways, is_mongo_configured
from utils.db_sql import (
    get_alert_history,
    get_latest_fx_rate,
    get_stores_from_sql,
    get_users,
    get_wishlist_alerts,
    is_sql_configured,
)
from utils.stores import FALLBACK_STORE_MAP


def safe_float(value: Any, default: float = 0.0) -> float:
    """Safely convert numeric/Decimal/string values to float."""
    if value is None or value == "":
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def safe_int(value: Any, default: int = 0) -> int:
    """Safely convert numeric/string values to int."""
    if value is None or value == "":
        return default
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


def parse_worth_usd(worth_str: Any) -> float:
    """Parse GamerPower worth string like '$19.99' into float USD."""
    if not worth_str:
        return 0.0
    text = str(worth_str).strip()
    if text.upper() == "N/A":
        return 0.0
    match = re.search(r"(\d+(?:\.\d+)?)", text.replace(",", ""))
    return float(match.group(1)) if match else 0.0


@st.cache_data(ttl=120, show_spinner=False)
def load_deals(limit: int = 100) -> list[dict[str, Any]]:
    """Cached load of PC game deals from MongoDB Atlas."""
    if not is_mongo_configured():
        return []
    try:
        return get_deals(limit=limit, cached=True)
    except Exception:
        return []


@st.cache_data(ttl=120, show_spinner=False)
def load_giveaways(limit: int = 50) -> list[dict[str, Any]]:
    """Cached load of free PC game giveaways from MongoDB Atlas."""
    if not is_mongo_configured():
        return []
    try:
        return get_giveaways(limit=limit, cached=True)
    except Exception:
        return []


@st.cache_data(ttl=120, show_spinner=False)
def load_automation_logs(limit: int = 20) -> list[dict[str, Any]]:
    """Cached load of Make.com automation logs from MongoDB Atlas."""
    if not is_mongo_configured():
        return []
    try:
        return get_automation_logs(limit=limit, cached=True)
    except Exception:
        return []


@st.cache_data(ttl=120, show_spinner=False)
def load_fx_rate() -> dict[str, Any]:
    """Cached load of latest USD->THB exchange rate from Snowflake FX_RATES."""
    return get_latest_fx_rate()


@st.cache_data(ttl=300, show_spinner=False)
def load_store_map() -> dict[str, str]:
    """Merge static store map with live Snowflake STORES table."""
    merged = dict(FALLBACK_STORE_MAP)
    if is_sql_configured():
        sql_stores = get_stores_from_sql()
        merged.update(sql_stores)
    return merged


@st.cache_data(ttl=60, show_spinner=False)
def load_users() -> list[dict[str, Any]]:
    """Cached load of users from Snowflake USERS."""
    if not is_sql_configured():
        return []
    try:
        return get_users()
    except Exception:
        return []


@st.cache_data(ttl=60, show_spinner=False)
def load_wishlist_alerts() -> list[dict[str, Any]]:
    """Cached load of wishlist alerts joined with USERS from Snowflake."""
    if not is_sql_configured():
        return []
    try:
        return get_wishlist_alerts()
    except Exception:
        return []


@st.cache_data(ttl=60, show_spinner=False)
def load_alert_history(limit: int = 50) -> list[dict[str, Any]]:
    """Cached load of notification history from Snowflake ALERT_HISTORY."""
    if not is_sql_configured():
        return []
    try:
        return get_alert_history(limit=limit)
    except Exception:
        return []


def clear_all_caches() -> None:
    """Clear Streamlit cached data so fresh DB writes show immediately."""
    st.cache_data.clear()


def render_sidebar_footer() -> None:
    """Render live sync metadata and refresh button at the bottom of the sidebar."""
    st.sidebar.divider()
    fx = load_fx_rate()
    rate_val = safe_float(fx.get("usd_to_thb"), 34.5)
    rate_date = fx.get("rate_date") or "-"
    st.sidebar.caption(f"💱 1 USD = ฿{rate_val:.2f} (Snowflake FX: {rate_date})")

    logs = load_automation_logs(limit=1)
    if logs:
        last_run = logs[0].get("ran_at", "-")
        st.sidebar.caption(f"⚡ Sync ล่าสุด (Make): {last_run}")

    if st.sidebar.button("🔄 รีเฟรชข้อมูลล่าสุด", width="stretch", key="sidebar_refresh_btn"):
        clear_all_caches()
        st.rerun()
