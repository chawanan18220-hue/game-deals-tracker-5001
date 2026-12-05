# PC Game Deals, Free Giveaways & Wishlist Alert Tracker
       
       Deal Alert เป็นการพัฒนาแพลตฟอร์มสำหรับรวบรวมและติดตามข้อมูลโปรโมชั่นเกม PC จากร้านค้าออนไลน์มากกว่า 20 แห่ง เพื่อช่วยให้ผู้ใช้งานสามารถค้นหาเกมที่กำลังลดราคา 
ตรวจสอบเกมที่เปิดให้ดาวน์โหลดฟรี และติดตามการเปลี่ยนแปลงของราคาเกมได้ภายในระบบเดียวระบบมีความสามารถในการแปลงราคาจากสกุลเงินต่างประเทศเป็นเงินบาทโดยอัตโนมัติ 
พร้อมทั้งแสดงประวัติการเปลี่ยนแปลงของราคาเกมในรูปแบบกราฟ เพื่อช่วยให้ผู้ใช้งานวิเคราะห์แนวโน้มราคาและตัดสินใจซื้อเกมได้อย่างเหมาะสม 
นอกจากนี้ ผู้ใช้งานยังสามารถเพิ่มเกมที่สนใจลงใน Wishlist และกำหนดราคาเป้าหมาย เพื่อให้ระบบแจ้งเตือนเมื่อเกมมีราคาลดลงถึงระดับที่ต้องการ

ในการนำเทคโนโลยีด้าน Data Analytics, Database Management และ Workflow Automation มาประยุกต์ใช้ร่วมกัน 
โดยใช้ Streamlit ในการพัฒนาส่วนติดต่อผู้ใช้งาน, Plotly สำหรับการแสดงผลข้อมูลเชิงวิเคราะห์, Snowflake สำหรับจัดเก็บข้อมูลเชิงสัมพันธ์, 
MongoDB Atlas สำหรับจัดเก็บข้อมูลเกมและประวัติราคา และ Make.com สำหรับจัดการกระบวนการดึงข้อมูลและส่งการแจ้งเตือนแบบอัตโนมัติ

เป้าหมายของโครงการคือการสร้างระบบที่ช่วยให้ผู้ใช้งานเข้าถึงข้อมูลโปรโมชั่นเกมได้สะดวก รวดเร็ว และเป็นระบบมากขึ้น รวมถึงแสดงให้เห็นถึงการประยุกต์ใช้เทคโนโลยีหลายด้านในการพัฒนาแพลตฟอร์มจัดการและวิเคราะห์ข้อมูลในรูปแบบอัตโนมัติ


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
