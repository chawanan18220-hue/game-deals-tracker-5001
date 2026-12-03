# คู่มือปฏิบัติงานขั้นตอนที่ 1 (Day 1 Setup Guide: MongoDB + Snowflake + Make.com)

เอกสารนี้สรุปขั้นตอนการตั้งค่าระบบพื้นฐานทั้งฝั่ง **NoSQL (MongoDB Atlas)**, **SQL (Snowflake)** และ **Automation (Make.com)** ให้พร้อมใช้งานภายในวันแรก

---

## ส่วนที่ A: ตั้งค่า NoSQL — MongoDB Atlas (ฟรี M0 Sandbox)

1. ไปที่ [https://www.mongodb.com/cloud/atlas](https://www.mongodb.com/cloud/atlas) แล้วสมัคร/เข้าสู่ระบบ
2. สร้าง Cluster แพ็กเกจ **M0 (FREE)**
3. **สร้าง Database User (Security → Database Access):** ตั้ง Username/Password (แนะนำตัวอักษรภาษาอังกฤษและตัวเลขล้วน)
4. **เปิด Network Access:** เข้าเมนู **IP Access List → + Add IP Address** → พิมพ์ `0.0.0.0/0` → กด **Confirm** จนสถานะขึ้น **Active**
5. **นำ URI ใส่ไฟล์ `.env`:** กดปุ่ม **Connect → Drivers → Python** คัดลอก URI ไปใส่บรรทัด `MONGO_URI=` ใน `D:\5001 project\.env`

---

## ส่วนที่ B: ตั้งค่า SQL — Snowflake (ตรงกับเนื้อหา Week 10)

> หากบัญชี Snowflake จาก Week 10 ยังใช้งานได้อยู่ สามารถใช้ต่อได้ทันที (หรือให้เพื่อนในกลุ่มสมัคร Free Trial 30 วันใหม่ได้โดยไม่ต้องใช้บัตรเครดิต)

1. เข้าสู่หน้าเว็บ **Snowflake (Snowsight)** ที่ [https://app.snowflake.com](https://app.snowflake.com)
2. **หาค่า Account Identifier (`SNOWFLAKE_ACCOUNT`):**
   - ดูที่มุมซ้ายล่างของหน้าเว็บ Snowsight (รูปโปรไฟล์/ชื่อบัญชี) → ชี้หรือคลิกที่ชื่อ Account → กด **Copy account identifier**
   - หรือดูจาก URL ของ Snowsight เช่น `https://app.snowflake.com/ap-southeast-1/abc12345/` หรือรูปแบบ `<orgname>-<accountname>` (ใช้แบบ `orgname-accountname` หรือ `xy12345.ap-southeast-1.aws` ตามที่ปุ่ม Copy account identifier ให้มา — *ไม่ต้องใส่ `https://` หรือ `.snowflakecomputing.com`*)
3. **ตรวจสอบ Warehouse:**
   - ตรวจสอบชื่อ Warehouse ที่ใช้งานได้ได้ที่เมนูซ้าย **Admin → Warehouses** (เช่น `SNOWFLAKE_LEARNING_WH` หรือ `COMPUTE_WH`)
4. **กรอกค่าลงในไฟล์ `D:\5001 project\.env`:**
   ```dotenv
   SNOWFLAKE_ACCOUNT=ค่าที่คัดลอกมา (เช่น orgname-accountname)
   SNOWFLAKE_USER=ชื่อ_username_ที่ใช้ล็อกอิน_Snowflake
   SNOWFLAKE_PASSWORD=รหัสผ่าน_Snowflake
   SNOWFLAKE_WAREHOUSE=SNOWFLAKE_LEARNING_WH
   SNOWFLAKE_DATABASE=GAME_DEALS_DB
   SNOWFLAKE_SCHEMA=PUBLIC
   SNOWFLAKE_ROLE=
   ```
   *(หมายเหตุ: ถ้าบัญชีใช้สิทธิ์ Default ไม่ต้องแก้ `SNOWFLAKE_ROLE=` ให้ปล่อยว่างไว้ได้เลย หรือใส่ `ACCOUNTADMIN` หากต้องการระบุ)*
5. **สร้างฐานข้อมูลและ 5 ตารางใน Snowflake (เลือกวิธีใดวิธีหนึ่ง):**
   - **วิธีที่ 1 (ง่ายสุด — รันจาก Python):**
     ```powershell
     & "D:\5001 project\.venv\Scripts\python.exe" "D:\5001 project\scripts\test_sql.py" --init
     ```
   - **วิธีที่ 2 (รันในหน้าเว็บ Snowsight):** เข้า **Projects → Worksheets → + SQL Worksheet** → คัดลอกโค้ดทั้งหมดจาก `D:\5001 project\sql\schema.sql` มาวางแล้วกด **Run All**

---

## ส่วนที่ C: ทดสอบเชื่อมต่อทั้ง 2 ฐานข้อมูลจาก Python

เปิด PowerShell แล้วรันคำสั่งทั้ง 2 ตัวนี้:

```powershell
# 1. ทดสอบ NoSQL (MongoDB Atlas)
& "D:\5001 project\.venv\Scripts\python.exe" "D:\5001 project\scripts\test_mongodb.py"

# 2. ทดสอบ SQL (Snowflake) พร้อมเช็ค 5 ตาราง
& "D:\5001 project\.venv\Scripts\python.exe" "D:\5001 project\scripts\test_sql.py"
```

**ผลลัพธ์ที่ต้องได้:**
- `test_mongodb.py` → ขึ้น `PING: OK` และ `WRITE/READ/DELETE TEST: OK`
- `test_sql.py` → ขึ้น `PING: OK` และแสดงตารางครบทั้ง 5 ตาราง (`USERS`, `STORES`, `WISHLIST_ALERTS`, `ALERT_HISTORY`, `FX_RATES`) โดยตาราง `STORES` จะมีข้อมูลเริ่มต้น 9 ร้านค้า

---

## ส่วนที่ D: สมัคร Make.com และเชื่อมทั้ง MongoDB + Snowflake

1. ไปที่ [https://www.make.com](https://www.make.com) สมัครบัญชีฟรี (ได้ 1,000 Operations/เดือน)
2. ไปที่เมนู **Connections → Add connection**:
   - **Connection 1: MongoDB**
     - ใส่ `MONGO_URI` ของ MongoDB Atlas และตั้ง Database Name = `game_deals_db`
   - **Connection 2: Snowflake**
     - กรอก **Account**, **Username**, **Password**, **Warehouse** (`SNOWFLAKE_LEARNING_WH`), **Database** (`GAME_DEALS_DB`), **Schema** (`PUBLIC`) ให้ตรงกับค่าใน `.env`
3. กด **Save** และเช็คว่าทั้ง 2 Connections ผ่านเรียบร้อย

---

## ส่วนที่ E: ทดสอบรันหน้าเว็บ Streamlit ตั้งต้น

```powershell
cd "D:\5001 project"
& "D:\5001 project\.venv\Scripts\streamlit.exe" run "D:\5001 project\app.py"
```

เปิด `http://localhost:8501` แล้วเช็คว่าการ์ด **SQL (Snowflake)** และ **NoSQL (MongoDB)** ขึ้นสถานะสีเขียว **เชื่อมต่อแล้ว** ทั้งคู่ครับ
