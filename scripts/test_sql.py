"""Day 1 check script: verify Snowflake SQL connection and schema tables."""

import argparse
from pathlib import Path
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.db_sql import (
    EXPECTED_TABLES,
    get_snowflake_config,
    get_table_counts,
    init_sql_schema,
    is_sql_configured,
    list_sql_tables,
    ping_sql,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Test Snowflake connection and schema.")
    parser.add_argument(
        "--init",
        action="store_true",
        help="Run sql/schema.sql to create database, 5 tables, and seed stores.",
    )
    args = parser.parse_args()

    print("=" * 65)
    print("Day 1 Snowflake SQL Connection Test")
    print("=" * 65)

    if not is_sql_configured():
        print("\nSTATUS: PENDING_USER_CONFIG")
        print("ยังไม่ได้ตั้งค่าข้อมูลเชื่อมต่อ Snowflake จริงในไฟล์:")
        print(f"  {PROJECT_ROOT / '.env'}")
        print("\nขั้นตอนถัดไป:")
        print("  1. ดูวิธีหาค่า Snowflake Account Identifier ใน docs/DAY1_SETUP_GUIDE.md ส่วนที่ B")
        print("  2. กรอก SNOWFLAKE_ACCOUNT, SNOWFLAKE_USER, SNOWFLAKE_PASSWORD ในไฟล์ .env")
        print("  3. รันคำสั่งนี้พร้อม --init เพื่อสร้างฐานข้อมูลและ 5 ตารางอัตโนมัติ:")
        print('     & "D:\\5001 project\\.venv\\Scripts\\python.exe" "D:\\5001 project\\scripts\\test_sql.py" --init')
        return 0

    ok, msg = ping_sql()
    if not ok:
        print(f"\nPING: FAILED\nรายละเอียด: {msg}")
        return 1

    print(f"\nPING: OK ({msg})")
    cfg = get_snowflake_config()
    print(f"Target Database/Schema: {cfg['database']}.{cfg['schema']}")

    if args.init:
        print("\nRunning sql/schema.sql...")
        init_ok, init_msg = init_sql_schema()
        print(f"SCHEMA INIT: {'OK' if init_ok else 'FAILED'} ({init_msg})")
        if not init_ok:
            return 1

    tables = list_sql_tables()
    missing = [t for t in EXPECTED_TABLES if t not in tables]
    print(f"Tables found ({len(tables)}): {', '.join(tables) if tables else '(ยังไม่มีตาราง)'}")

    if missing:
        print(f"MISSING TABLES: {', '.join(missing)}")
        print("รันคำสั่งนี้เพื่อสร้างฐานข้อมูลและ 5 ตารางอัตโนมัติ:")
        print('  & "D:\\5001 project\\.venv\\Scripts\\python.exe" "D:\\5001 project\\scripts\\test_sql.py" --init')
        return 0

    counts = get_table_counts()
    print("Row counts:")
    for table_name in EXPECTED_TABLES:
        print(f"  - {table_name.upper()}: {counts.get(table_name, 0)} rows")

    print("\nSQL Database (Snowflake) พร้อมใช้งานแล้ว!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
