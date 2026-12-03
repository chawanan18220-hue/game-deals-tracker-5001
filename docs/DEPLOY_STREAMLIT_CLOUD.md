# คู่มือ Deploy ขึ้น Streamlit Community Cloud (ฟรี)

---

## 1. สิ่งที่ต้องตรวจก่อนอัปโหลดขึ้น GitHub
- ไฟล์ `.gitignore` กัน **`.env`** และ **`.venv/`** ไว้เรียบร้อยแล้ว (ห้ามอัปโหลดรหัสผ่านและ Token ขึ้น GitHub เด็ดขาด)
- ไฟล์หลักสำหรับรันแอปคือ **`app.py`** และไฟล์ไลบรารีคือ **`requirements.txt`**

---

## 2. ขั้นตอน Deploy บน Streamlit Community Cloud (~3–5 นาที)

1. อัปโหลดโค้ดจาก `D:\5001 project` ขึ้น GitHub Repository ของคุณ (ตั้งเป็น Public หรือ Private ก็ได้)
2. เข้าเว็บ **[https://share.streamlit.io](https://share.streamlit.io)** แล้วล็อกอินด้วยบัญชี **GitHub**
3. กดปุ่ม **Create app** (หรือ **Deploy an app**) → เลือก **Yep, I have an app**
4. กรอกข้อมูล 3 ช่อง:
   - **Repository:** เลือก Repo ของโปรเจคนี้
   - **Branch:** `main`
   - **Main file path:** `app.py`
5. กด **Advanced settings...** (หรือไปตั้งหลัง Deploy ที่เมนู **⋮ → Settings → Secrets**) แล้วคัดลอกแม่แบบด้านล่างไปวางโดยแทนค่าจริงจากไฟล์ `.env` ในเครื่องของคุณ:

```toml
# MongoDB Atlas (NoSQL)
MONGO_URI = "mongodb+srv://<username>:<password>@<cluster>.mongodb.net/?retryWrites=true&w=majority"
MONGO_DB_NAME = "game_deals_db"

# Snowflake (SQL)
SNOWFLAKE_ACCOUNT = "sg40450.ap-southeast-7.aws"
SNOWFLAKE_USER = "PROJECT_USER"
SNOWFLAKE_PASSWORD = "วาง_Token_PAT_ของคุณ"
SNOWFLAKE_WAREHOUSE = "SNOWFLAKE_LEARNING_WH"
SNOWFLAKE_DATABASE = "GAME_DEALS_DB"
SNOWFLAKE_SCHEMA = "PUBLIC"
SNOWFLAKE_ROLE = "SYSADMIN"

# Make.com Webhook & Telegram
MAKE_WEBHOOK_URL = "วาง_Webhook_URL_จาก_Make_Scenario_2"
TELEGRAM_CHAT_ID = "วาง_Chat_ID_ของคุณ"
DEFAULT_NOTIFY_EMAIL = "อีเมลของคุณ"
```

6. กด **Save** และ **Deploy!** รอประมาณ 2–3 นาที จะได้ลิงก์เว็บออนไลน์พร้อมใช้งานและส่งให้อาจารย์ตรวจได้ทันทีครับ

---

## 3. ข้อแนะนำวันพรีเซนต์ (6 ธ.ค.)
- หากไม่มีคนเข้าเว็บเกิน 1–2 วัน Streamlit แผนฟรีจะพักแอปไว้ (Sleep) — ก่อนพรีเซนต์ 3 นาที ให้เปิดลิงก์แล้วกด **"Yes, get this app back up!"** เพื่อปลุกแอปให้พร้อมใช้งานครับ
