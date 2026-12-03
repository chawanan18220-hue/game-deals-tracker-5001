# PC Game Deals, Free Giveaways & Wishlist Alert Tracker

โปรเจค Final Project (กลุ่ม 3–4 คน | กำหนดส่ง 6 ธ.ค. 2026 18:00 น.) ที่รวมดีลเกม PC ลดราคาจากกว่า 20 ร้านค้า, เกมแจกฟรีประจำวัน, แปลงราคาเป็นเงินบาทอัตโนมัติ และแจ้งเตือนเมื่อเกมใน Wishlist ลดราคาต่ำกว่าเป้าหมาย โดยใช้เครื่องมือครบทั้ง 4 ข้อตามโจทย์:

1. **Streamlit** — Web UI 4 หน้า + กราฟวิเคราะห์ Plotly
2. **Make.com** — Automation Workflows (ดึง APIs รายวัน, เช็ค Wishlist, Instant Webhook)
3. **SQL Database (Snowflake)** — เก็บข้อมูลสัมพันธ์ `USERS`, `STORES`, `WISHLIST_ALERTS`, `ALERT_HISTORY`, `FX_RATES`
4. **NoSQL Database (MongoDB Atlas)** — เก็บ Document ข้อมูลเกม `deals` (พร้อม Nested Array `price_history[]`), `giveaways`, `automation_logs`

---

## โครงสร้างโฟลเดอร์โปรเจค (`D:\5001 project`)

```text
D:\5001 project\
├── docs\
│   ├── PROJECT_PLAN.md          # แผนแม่บท สถาปัตยกรรม SQL+NoSQL แบ่งงานกลุ่ม และแผนรายวัน
│   ├── DAY1_SETUP_GUIDE.md      # คู่มือตั้งค่า MongoDB Atlas, Snowflake และ Make.com
│   └── MAKE_BLUEPRINT_GUIDE.md  # คู่มือต่อบล็อก Make.com ทั้ง 3 Scenarios (วันที่ 30 พ.ย. - 1 ธ.ค.)
├── sql\
│   └── schema.sql               # DDL สร้างฐานข้อมูล GAME_DEALS_DB และ 5 ตารางใน Snowflake
├── scripts\
│   ├── test_apis.py             # ทดสอบ Public APIs ทั้ง 4 ตัว (CheapShark, GamerPower, Frankfurter)
│   ├── test_mongodb.py          # ทดสอบเชื่อมต่อ/เขียน/อ่าน MongoDB Atlas (NoSQL)
│   └── test_sql.py              # ทดสอบเชื่อมต่อ/สร้างตาราง Snowflake (SQL)
├── utils\
│   ├── __init__.py
│   ├── db.py                    # ตัวจัดการเชื่อมต่อ MongoDB Atlas (NoSQL)
│   ├── db_sql.py                # ตัวจัดการเชื่อมต่อ Snowflake (SQL) + JOIN queries
│   ├── stores.py                # แปลง store_id ของ CheapShark เป็นชื่อร้านค้า
│   └── make_webhook.py          # ส่งคำสั่ง Webhook ไปยัง Make.com
├── pages\                       # หน้าย่อย Streamlit (พัฒนาต่อวันที่ 2-3 ธ.ค.)
├── app.py                       # หน้าหลัก Streamlit (System Health Check SQL+NoSQL & Live API Preview)
├── requirements.txt             # รายการไลบรารี Python
├── .env.example                 # ตัวอย่างตัวแปรสภาพแวดล้อม
├── .env                         # ตัวแปรสภาพแวดล้อมจริง (ไม่ถูกอัปโหลดขึ้น Git)
└── .gitignore
```

---

## เริ่มต้นใช้งานอย่างรวดเร็ว (Windows PowerShell)

> **หมายเหตุ:** เนื่องจากชื่อโฟลเดอร์มีช่องว่าง (`5001 project`) กรุณาใส่เครื่องหมายคำพูดครอบ Path ทุกครั้ง

### 1. ทดสอบ Public APIs ทั้ง 4 แหล่ง
```powershell
& "D:\5001 project\.venv\Scripts\python.exe" "D:\5001 project\scripts\test_apis.py"
```

### 2. ทดสอบเชื่อมต่อ NoSQL (MongoDB Atlas)
```powershell
& "D:\5001 project\.venv\Scripts\python.exe" "D:\5001 project\scripts\test_mongodb.py"
```

### 3. ทดสอบเชื่อมต่อและสร้าง 5 ตาราง SQL (Snowflake)
```powershell
& "D:\5001 project\.venv\Scripts\python.exe" "D:\5001 project\scripts\test_sql.py" --init
```

### 4. เปิดหน้าเว็บ Streamlit
```powershell
cd "D:\5001 project"
& "D:\5001 project\.venv\Scripts\streamlit.exe" run "D:\5001 project\app.py"
```

---

## เอกสารอ้างอิงภายในโปรเจค
- [แผนแม่บทโปรเจค (Snowflake + MongoDB) และแผนรายวัน](docs/PROJECT_PLAN.md)
- [คู่มือปฏิบัติงานขั้นตอนที่ 1 (MongoDB + Snowflake + Make.com)](docs/DAY1_SETUP_GUIDE.md)
- [คู่มือสร้าง Scenarios ใน Make.com](docs/MAKE_BLUEPRINT_GUIDE.md)
- [SQL Schema (5 ตาราง Snowflake)](sql/schema.sql)
