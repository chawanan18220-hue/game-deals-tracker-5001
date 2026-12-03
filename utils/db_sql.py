"""Snowflake SQL connection and CRUD helpers for Game Deals & Wishlist Tracker."""

from contextlib import contextmanager
from typing import Any, Iterator

import snowflake.connector
from snowflake.connector import DictCursor

from utils.db import DEFAULT_EXCHANGE_RATE, PROJECT_ROOT, get_config_value

EXPECTED_TABLES: tuple[str, ...] = (
    "users",
    "stores",
    "wishlist_alerts",
    "alert_history",
    "fx_rates",
)


def _normalize_row(row: dict[str, Any]) -> dict[str, Any]:
    """Normalize Snowflake DictCursor keys to lowercase."""
    return {str(k).lower(): v for k, v in row.items()}


def get_snowflake_config() -> dict[str, str]:
    """Read Snowflake connection configuration from .env or Streamlit secrets."""
    return {
        "account": get_config_value("SNOWFLAKE_ACCOUNT"),
        "user": get_config_value("SNOWFLAKE_USER"),
        "password": get_config_value("SNOWFLAKE_PASSWORD"),
        "warehouse": get_config_value("SNOWFLAKE_WAREHOUSE", "SNOWFLAKE_LEARNING_WH") or "SNOWFLAKE_LEARNING_WH",
        "database": get_config_value("SNOWFLAKE_DATABASE", "GAME_DEALS_DB") or "GAME_DEALS_DB",
        "schema": get_config_value("SNOWFLAKE_SCHEMA", "PUBLIC") or "PUBLIC",
        "role": get_config_value("SNOWFLAKE_ROLE"),
    }


def is_sql_configured() -> bool:
    """Return True if Snowflake account, user, and password are set with real values."""
    cfg = get_snowflake_config()
    placeholders = (
        "<orgname-accountname>",
        "<snowflake_username>",
        "<snowflake_password>",
        "<password>",
    )
    for key in ("account", "user", "password"):
        val = cfg.get(key, "").strip()
        if not val or any(token in val for token in placeholders):
            return False
    return True


def create_sql_connection(use_db_schema: bool = True) -> snowflake.connector.SnowflakeConnection:
    """Create a fresh Snowflake connection."""
    if not is_sql_configured():
        raise ValueError("Snowflake credentials are not configured yet in .env or Streamlit secrets.")

    cfg = get_snowflake_config()
    kwargs: dict[str, Any] = {
        "account": cfg["account"],
        "user": cfg["user"],
        "password": cfg["password"],
        "warehouse": cfg["warehouse"],
        "login_timeout": 15,
        "network_timeout": 15,
    }
    if cfg["role"]:
        kwargs["role"] = cfg["role"]
    if use_db_schema:
        kwargs["database"] = cfg["database"]
        kwargs["schema"] = cfg["schema"]

    return snowflake.connector.connect(**kwargs)


@contextmanager
def sql_connection(use_db_schema: bool = True) -> Iterator[snowflake.connector.SnowflakeConnection]:
    """Context manager that opens and closes a Snowflake connection cleanly."""
    conn = create_sql_connection(use_db_schema=use_db_schema)
    try:
        yield conn
    finally:
        conn.close()


def ping_sql() -> tuple[bool, str]:
    """Ping Snowflake and return (success, short_version_or_error)."""
    if not is_sql_configured():
        return False, "ยังไม่ได้ตั้งค่า SNOWFLAKE_ACCOUNT / USER / PASSWORD ในไฟล์ .env"

    try:
        with sql_connection(use_db_schema=False) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT CURRENT_VERSION(), CURRENT_WAREHOUSE(), CURRENT_USER();")
                row = cur.fetchone()
                version = row[0] if row else "Snowflake"
                warehouse = row[1] or get_snowflake_config()["warehouse"]
                return True, f"เชื่อมต่อสำเร็จ (Snowflake v{version} | WH: {warehouse})"
    except Exception as exc:
        return False, f"ไม่สามารถเชื่อมต่อ Snowflake ได้: {exc}"


def list_sql_tables() -> list[str]:
    """Return sorted lowercase table names in the configured Snowflake database/schema."""
    if not is_sql_configured():
        return []

    cfg = get_snowflake_config()
    db_name = cfg["database"].upper()
    schema_name = cfg["schema"].upper()

    with sql_connection(use_db_schema=False) as conn:
        with conn.cursor() as cur:
            cur.execute("SHOW DATABASES LIKE %s;", (db_name,))
            if not cur.fetchall():
                return []

            cur.execute(
                f"""
                SELECT TABLE_NAME
                FROM "{db_name}".INFORMATION_SCHEMA.TABLES
                WHERE TABLE_SCHEMA = %s AND TABLE_TYPE = 'BASE TABLE'
                ORDER BY TABLE_NAME;
                """,
                (schema_name,),
            )
            return [str(r[0]).lower() for r in cur.fetchall()]


def get_table_counts() -> dict[str, int]:
    """Return row counts for existing expected tables."""
    existing = set(list_sql_tables())
    counts: dict[str, int] = {}
    if not existing:
        return counts

    cfg = get_snowflake_config()
    db_name = cfg["database"].upper()
    schema_name = cfg["schema"].upper()

    with sql_connection(use_db_schema=False) as conn:
        with conn.cursor() as cur:
            for table_name in EXPECTED_TABLES:
                if table_name in existing:
                    cur.execute(f'SELECT COUNT(*) FROM "{db_name}"."{schema_name}"."{table_name.upper()}";')
                    counts[table_name] = int(cur.fetchone()[0])
    return counts


def init_sql_schema() -> tuple[bool, str]:
    """Execute sql/schema.sql on Snowflake to create database, 5 tables, and seed stores."""
    schema_path = PROJECT_ROOT / "sql" / "schema.sql"
    if not schema_path.exists():
        return False, f"ไม่พบไฟล์ {schema_path}"

    sql_text = schema_path.read_text(encoding="utf-8")
    try:
        with sql_connection(use_db_schema=False) as conn:
            for cur in conn.execute_string(sql_text):
                cur.close()
        tables = list_sql_tables()
        missing = [t for t in EXPECTED_TABLES if t not in tables]
        if missing:
            return False, f"รัน schema แล้วแต่ยังขาดตาราง: {', '.join(missing)}"
        return True, f"สร้างฐานข้อมูลและตารางครบ {len(EXPECTED_TABLES)} ตารางใน Snowflake เรียบร้อยแล้ว"
    except Exception as exc:
        return False, f"รัน schema.sql บน Snowflake ไม่สำเร็จ: {exc}"


def get_latest_fx_rate() -> dict[str, Any]:
    """Fetch latest USD->THB rate from Snowflake FX_RATES table with safe fallback."""
    if not is_sql_configured():
        return {"usd_to_thb": DEFAULT_EXCHANGE_RATE, "rate_date": None, "source": "default"}

    try:
        with sql_connection(use_db_schema=True) as conn:
            with conn.cursor(DictCursor) as cur:
                cur.execute(
                    """
                    SELECT RATE_DATE, USD_TO_THB, UPDATED_AT
                    FROM FX_RATES
                    ORDER BY RATE_DATE DESC
                    LIMIT 1;
                    """
                )
                row = cur.fetchone()
                if row:
                    norm = _normalize_row(row)
                    return {
                        "usd_to_thb": float(norm["usd_to_thb"]),
                        "rate_date": str(norm["rate_date"]),
                        "updated_at": norm["updated_at"],
                        "source": "sql",
                    }
    except Exception:
        pass

    return {"usd_to_thb": DEFAULT_EXCHANGE_RATE, "rate_date": None, "source": "default"}


def get_stores_from_sql() -> dict[str, str]:
    """Fetch STORE_ID -> STORE_NAME mapping from Snowflake STORES table."""
    if not is_sql_configured():
        return {}

    try:
        with sql_connection(use_db_schema=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT STORE_ID, STORE_NAME FROM STORES WHERE IS_ACTIVE = TRUE;")
                return {str(r[0]): str(r[1]) for r in cur.fetchall()}
    except Exception:
        return {}


def get_users() -> list[dict[str, Any]]:
    """Fetch all registered users ordered by USER_ID ascending."""
    if not is_sql_configured():
        return []

    with sql_connection(use_db_schema=True) as conn:
        with conn.cursor(DictCursor) as cur:
            cur.execute("SELECT USER_ID, USERNAME, EMAIL, CREATED_AT FROM USERS ORDER BY USER_ID ASC;")
            return [_normalize_row(r) for r in cur.fetchall()]


def create_user(username: str, email: str) -> int:
    """Upsert a user by EMAIL and return USER_ID."""
    clean_username = username.strip()
    clean_email = email.strip()
    with sql_connection(use_db_schema=True) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                MERGE INTO USERS AS t
                USING (SELECT %s AS USERNAME, %s AS EMAIL) AS s
                ON t.EMAIL = s.EMAIL
                WHEN MATCHED THEN
                    UPDATE SET USERNAME = s.USERNAME
                WHEN NOT MATCHED THEN
                    INSERT (USERNAME, EMAIL) VALUES (s.USERNAME, s.EMAIL);
                """,
                (clean_username, clean_email),
            )
            cur.execute("SELECT USER_ID FROM USERS WHERE EMAIL = %s;", (clean_email,))
            return int(cur.fetchone()[0])


def get_wishlist_alerts() -> list[dict[str, Any]]:
    """Fetch wishlist alerts joined with USERS."""
    if not is_sql_configured():
        return []

    with sql_connection(use_db_schema=True) as conn:
        with conn.cursor(DictCursor) as cur:
            cur.execute(
                """
                SELECT
                    w.ALERT_ID,
                    w.USER_ID,
                    u.USERNAME,
                    u.EMAIL,
                    w.GAME_KEYWORD,
                    w.TARGET_PRICE_USD,
                    w.ACTIVE,
                    w.LAST_MATCHED_PRICE_USD,
                    w.LAST_NOTIFIED_AT,
                    w.CREATED_AT
                FROM WISHLIST_ALERTS w
                JOIN USERS u ON w.USER_ID = u.USER_ID
                ORDER BY w.CREATED_AT DESC;
                """
            )
            return [_normalize_row(r) for r in cur.fetchall()]


def add_wishlist_alert(user_id: int, game_keyword: str, target_price_usd: float) -> int:
    """Insert a new wishlist price alert rule and return ALERT_ID."""
    clean_keyword = game_keyword.strip()
    price_val = round(float(target_price_usd), 2)
    with sql_connection(use_db_schema=True) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO WISHLIST_ALERTS (USER_ID, GAME_KEYWORD, TARGET_PRICE_USD)
                VALUES (%s, %s, %s);
                """,
                (int(user_id), clean_keyword, price_val),
            )
            cur.execute(
                """
                SELECT MAX(ALERT_ID)
                FROM WISHLIST_ALERTS
                WHERE USER_ID = %s AND GAME_KEYWORD = %s;
                """,
                (int(user_id), clean_keyword),
            )
            return int(cur.fetchone()[0])


def toggle_wishlist_alert(alert_id: int, active: bool) -> None:
    """Enable or disable a wishlist alert rule."""
    with sql_connection(use_db_schema=True) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE WISHLIST_ALERTS SET ACTIVE = %s WHERE ALERT_ID = %s;",
                (bool(active), int(alert_id)),
            )


def delete_wishlist_alert(alert_id: int) -> int:
    """Delete a wishlist alert rule (and its child history) and return deleted alert count."""
    with sql_connection(use_db_schema=True) as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM ALERT_HISTORY WHERE ALERT_ID = %s;", (int(alert_id),))
            cur.execute("DELETE FROM WISHLIST_ALERTS WHERE ALERT_ID = %s;", (int(alert_id),))
            return cur.rowcount


def get_alert_history(limit: int = 50) -> list[dict[str, Any]]:
    """Fetch notification history joined across ALERT_HISTORY, WISHLIST_ALERTS, USERS, and STORES."""
    if not is_sql_configured():
        return []

    with sql_connection(use_db_schema=True) as conn:
        with conn.cursor(DictCursor) as cur:
            cur.execute(
                """
                SELECT
                    h.LOG_ID,
                    h.ALERT_ID,
                    u.USERNAME,
                    u.EMAIL,
                    w.GAME_KEYWORD,
                    h.MATCHED_TITLE,
                    COALESCE(s.STORE_NAME, h.STORE_ID, '-') AS STORE_NAME,
                    h.MATCHED_PRICE_USD,
                    h.DEAL_URL,
                    h.SENT_AT
                FROM ALERT_HISTORY h
                JOIN WISHLIST_ALERTS w ON h.ALERT_ID = w.ALERT_ID
                JOIN USERS u ON w.USER_ID = u.USER_ID
                LEFT JOIN STORES s ON h.STORE_ID = s.STORE_ID
                ORDER BY h.SENT_AT DESC
                LIMIT %s;
                """,
                (int(limit),),
            )
            return [_normalize_row(r) for r in cur.fetchall()]
