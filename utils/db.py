"""MongoDB Atlas (NoSQL) connection and query helpers for Game Deals & Wishlist Tracker."""

import os
from pathlib import Path
from typing import Any

import certifi
from dotenv import load_dotenv
from pymongo import DESCENDING, MongoClient
from pymongo.database import Database
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

DEFAULT_DB_NAME = "game_deals_db"
DEFAULT_EXCHANGE_RATE = 34.5


def get_config_value(key: str, default: str = "") -> str:
    """Read configuration from environment variables with Streamlit secrets fallback."""
    env_val = os.getenv(key, "").strip()
    if env_val:
        return env_val

    try:
        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass

    return default


def get_mongo_uri() -> str:
    """Return configured MongoDB connection string."""
    return get_config_value("MONGO_URI")


def get_db_name() -> str:
    """Return configured MongoDB database name."""
    return get_config_value("MONGO_DB_NAME", DEFAULT_DB_NAME) or DEFAULT_DB_NAME


def is_mongo_configured() -> bool:
    """Return True if MONGO_URI appears to be replaced with real credentials."""
    uri = get_mongo_uri()
    if not uri:
        return False
    placeholders = ("<username>", "<password>", "<cluster>")
    return not any(token in uri for token in placeholders)


def create_mongo_client() -> MongoClient:
    """Create a fresh MongoClient instance with Atlas-compatible TLS settings."""
    uri = get_mongo_uri()
    if not is_mongo_configured():
        raise ValueError("MONGO_URI is not configured yet in .env or Streamlit secrets.")

    return MongoClient(
        uri,
        serverSelectionTimeoutMS=5000,
        tlsCAFile=certifi.where(),
    )


@st.cache_resource(show_spinner=False)
def get_mongo_client() -> MongoClient:
    """Return a cached MongoClient instance for Streamlit."""
    return create_mongo_client()


def get_db(cached: bool = True) -> Database:
    """Return the target MongoDB database object."""
    client = get_mongo_client() if cached else create_mongo_client()
    return client[get_db_name()]


def ping_mongodb(cached: bool = False) -> tuple[bool, str]:
    """Ping MongoDB Atlas and return (success, status_message)."""
    if not is_mongo_configured():
        return False, "ยังไม่ได้ตั้งค่า MONGO_URI จริงในไฟล์ .env"

    try:
        client = get_mongo_client() if cached else create_mongo_client()
        client.admin.command("ping")
        return True, f"เชื่อมต่อ MongoDB Atlas ({get_db_name()}) สำเร็จ"
    except Exception as exc:
        return False, f"ไม่สามารถเชื่อมต่อ MongoDB ได้: {exc}"


def get_deals(limit: int = 100, cached: bool = True) -> list[dict[str, Any]]:
    """Fetch stored deals sorted by deal_rating descending."""
    if not is_mongo_configured():
        return []

    db = get_db(cached=cached)
    cursor = db["deals"].find({}, {"_id": 0}).sort("deal_rating", DESCENDING).limit(limit)
    return list(cursor)


def get_giveaways(limit: int = 50, cached: bool = True) -> list[dict[str, Any]]:
    """Fetch stored giveaways sorted by updated_at descending."""
    if not is_mongo_configured():
        return []

    db = get_db(cached=cached)
    cursor = db["giveaways"].find({}, {"_id": 0}).sort("updated_at", DESCENDING).limit(limit)
    return list(cursor)


def get_automation_logs(limit: int = 20, cached: bool = True) -> list[dict[str, Any]]:
    """Fetch recent Make.com automation run logs from MongoDB."""
    if not is_mongo_configured():
        return []

    db = get_db(cached=cached)
    cursor = db["automation_logs"].find({}, {"_id": 0}).sort("ran_at", DESCENDING).limit(limit)
    return list(cursor)
