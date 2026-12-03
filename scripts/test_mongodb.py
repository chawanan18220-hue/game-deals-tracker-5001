"""Day 1 check script: verify MongoDB Atlas connection and basic read/write."""

from datetime import datetime, timezone
from pathlib import Path
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.db import get_db, get_db_name, is_mongo_configured, ping_mongodb


def main() -> int:
    print("=" * 65)
    print("Day 1 MongoDB Atlas Connection Test")
    print("=" * 65)

    if not is_mongo_configured():
        print("\nSTATUS: PENDING_USER_CONFIG")
        print("ยังไม่ได้ตั้งค่า MONGO_URI จริงในไฟล์:")
        print(f"  {PROJECT_ROOT / '.env'}")
        print("\nขั้นตอนถัดไป:")
        print("  1. ทำตามคู่มือใน docs/DAY1_SETUP_GUIDE.md ส่วนที่ A (สร้าง MongoDB Atlas M0)")
        print("  2. เปิด Network Access เป็น 0.0.0.0/0 เพื่อให้ทั้งเครื่องเราและ Make.com เชื่อมต่อได้")
        print("  3. นำ Connection String มาวางแทนค่า MONGO_URI=... ในไฟล์ .env")
        print("  4. รันสคริปต์นี้อีกครั้งเพื่อตรวจสอบ PING: OK")
        return 0

    ok, msg = ping_mongodb(cached=False)
    if not ok:
        print(f"\nPING: FAILED\nรายละเอียด: {msg}")
        return 1

    print(f"\nPING: OK ({msg})")
    db = get_db(cached=False)
    collections = db.list_collection_names()
    print(f"Database: {get_db_name()}")
    print(f"Existing collections: {collections if collections else '(ยังไม่มี collection - จะถูกสร้างเมื่อเขียนข้อมูลครั้งแรก)'}")

    # Round-trip write/read/delete test in system_meta
    test_key = "_day1_connection_test"
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    meta = db["system_meta"]
    meta.update_one(
        {"key": test_key},
        {"$set": {"key": test_key, "status": "ok", "tested_at": now_iso}},
        upsert=True,
    )
    fetched = meta.find_one({"key": test_key}, {"_id": 0})
    meta.delete_one({"key": test_key})

    if not fetched or fetched.get("status") != "ok":
        print("WRITE/READ TEST: FAILED")
        return 1

    print("WRITE/READ/DELETE TEST: OK")
    print("\nพร้อมสำหรับขั้นตอนถัดไป (Make.com Connection และ Day 2 Scenario 1) แล้ว!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
