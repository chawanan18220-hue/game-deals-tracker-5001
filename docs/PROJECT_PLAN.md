# แผนแม่บท Final Project: PC Game Deals, Free Giveaways & Wishlist Alert Tracker

> **รายละเอียดโจทย์ Final Project:**
> - **กำหนดส่งและวันนำเสนอ:** 6 ธันวาคม 2026 เวลา 18:00 น. (30 คะแนน)
> - **ขนาดกลุ่ม:** 3–4 คน
> - **ข้อกำหนดทางเทคนิค (ครบทั้ง 4 ข้อและตรงกับเนื้อหาที่เรียนในวิชา):**
>   1. **Streamlit (User Interface)** — Web App 4 หน้า พร้อมกราฟและฟอร์มโต้ตอบ (Week 9–10)
>   2. **Automation (Workflow/Task Execution)** — **Make.com** (3 Scenarios)
>   3. **SQL Database** — **Snowflake** (5 ตารางสัมพันธ์) (Week 10)
>   4. **NoSQL Database** — **MongoDB Atlas** (3 Collections เก็บ Document & Nested Array) (Week 11–12)

---

## 1. ภาพรวมสถาปัตยกรรมระบบ (Polyglot Persistence Architecture)

```text
  [CheapShark API]     [GamerPower API]     [Frankfurter API]
   (ดีลลด 20+ ร้าน)      (เกมแจกฟรี PC)       (เรท USD->THB)
          │                   │                     │
          └───────────────────┼─────────────────────┘
                              ▼ (Schedule วันละ 1 ครั้ง)
             ┌─────────────────────────────────┐
             │  Make.com Scenario 1 (Daily)    │
             ├─────────────────────────────────┤
             │ • อัปเดต FX_RATES, STORES  ─────┼──▶ [SQL: Snowflake]
             │ • อัปเดต deals, giveaways  ─────┼──▶ [NoSQL: MongoDB Atlas]
             │ • บันทึก automation_logs  ──────┘
             └─────────────────────────────────┘
                              │
         ┌────────────────────┴────────────────────┐
         ▼                                         ▼
  [SQL: Snowflake]                       [NoSQL: MongoDB Atlas]
• USERS, STORES                         • deals (มี price_history[])
• WISHLIST_ALERTS, ALERT_HISTORY        • giveaways
• FX_RATES                              • automation_logs
         │                                         │
         └────────────────────┬────────────────────┘
                              ▼
             ┌─────────────────────────────────┐
             │   Streamlit Web App (4 หน้า)    │
             │ • รวมข้อมูล 2 DB (JOIN/Merge)   │
             │ • CRUD User & Wishlist -> SQL   │
             │ • กดปุ่มยิง Webhook ───────────┼──▶ [Make.com Scenario 2 & 3]
             └─────────────────────────────────┘    • อ่าน SQL (WISHLIST_ALERTS JOIN USERS)
                                                    • เช็ค API / ดึง Top 5 จาก NoSQL
                                                    • ส่ง Email/Discord + บันทึก SQL ALERT_HISTORY
```

### เหตุผลในการใช้ทั้ง SQL (Snowflake) และ NoSQL (MongoDB) ร่วมกัน

| ฐานข้อมูล | เก็บข้อมูลส่วนไหน | เหตุผลทางสถาปัตยกรรม |
| :--- | :--- | :--- |
| **SQL (Snowflake)** | `USERS`, `STORES`, `WISHLIST_ALERTS`, `ALERT_HISTORY`, `FX_RATES` | ข้อมูลผู้ใช้ เงื่อนไขแจ้งเตือน และประวัติการส่งมีโครงสร้างตายตัว ต้องใช้ Primary Key / Foreign Key รักษาความสัมพันธ์ (`JOIN`, `MERGE`, `GROUP BY`) และรองรับการวิเคราะห์เชิงตาราง (Data Warehouse) |
| **NoSQL (MongoDB Atlas)** | `deals`, `giveaways`, `automation_logs` | ข้อมูลจากหลายเว็บภายนอกมีโครงสร้างฟิลด์ไม่เท่ากัน (เช่น `deals` มี `steamRatingText`/`metacriticScore` ส่วน `giveaways` มี `worth_usd`/`platforms`) และ `deals` ต้องเก็บ `price_history[]` แบบ Nested Array เพื่อวิเคราะห์ราคาย้อนหลังโดยไม่ต้อง Join หลายตาราง |

---

## 2. แหล่งข้อมูลสาธารณะจากหลายเว็บ (Public APIs — ฟรี 100% ไม่ต้องใช้ API Key)

| แหล่งข้อมูล | Endpoint URL | ปลายทางในฐานข้อมูล |
| :--- | :--- | :--- |
| **CheapShark (Deals)** | `https://www.cheapshark.com/api/1.0/deals?pageSize=25&sortBy=Deal%20Rating&onSale=1` | MongoDB (`deals`) |
| **CheapShark (Stores)** | `https://www.cheapshark.com/api/1.0/stores` | Snowflake (`STORES`) |
| **GamerPower** | `https://www.gamerpower.com/api/giveaways?platform=pc&type=game` | MongoDB (`giveaways`) |
| **Frankfurter** | `https://api.frankfurter.app/latest?from=USD&to=THB` | Snowflake (`FX_RATES`) |

---

## 3. การออกแบบฐานข้อมูล SQL (Snowflake: `GAME_DEALS_DB.PUBLIC` — 5 ตาราง)

โค้ดสร้างตารางทั้งหมดอยู่ใน [sql/schema.sql](../sql/schema.sql)

```mermaid
erDiagram
    USERS ||--o{ WISHLIST_ALERTS : "creates"
    WISHLIST_ALERTS ||--o{ ALERT_HISTORY : "triggers"
    STORES ||--o{ ALERT_HISTORY : "matched_at"

    USERS {
        int USER_ID PK
        varchar USERNAME UK
        varchar EMAIL UK
        timestamp_ntz CREATED_AT
    }
    STORES {
        varchar STORE_ID PK
        varchar STORE_NAME
        boolean IS_ACTIVE
        timestamp_ntz UPDATED_AT
    }
    WISHLIST_ALERTS {
        int ALERT_ID PK
        int USER_ID FK
        varchar GAME_KEYWORD
        number TARGET_PRICE_USD
        boolean ACTIVE
        number LAST_MATCHED_PRICE_USD
        timestamp_ntz LAST_NOTIFIED_AT
        timestamp_ntz CREATED_AT
    }
    ALERT_HISTORY {
        int LOG_ID PK
        int ALERT_ID FK
        varchar MATCHED_TITLE
        varchar STORE_ID FK
        number MATCHED_PRICE_USD
        varchar DEAL_URL
        timestamp_ntz SENT_AT
    }
    FX_RATES {
        date RATE_DATE PK
        number USD_TO_THB
        timestamp_ntz UPDATED_AT
    }
```

---

## 4. การออกแบบฐานข้อมูล NoSQL (MongoDB Atlas: `game_deals_db` — 3 Collections)

### 4.1 `deals` (ดีลเกมลดราคา + ประวัติราคาย้อนหลัง)
- **Unique Filter Key สำหรับ Upsert:** `{"deal_id": "..."}`
- **หมายเหตุ:** แปลงตัวเลขที่ CheapShark ส่งมาเป็น String ให้เป็น Number (`parseNumber`) ก่อนบันทึก

```json
{
  "deal_id": "8Qubu0dkEUuvUGaDYbxXIgPXpf1E7CVy6IIzQTsvlfI%3D",
  "game_id": "144875",
  "title": "Holy Potatoes! A Weapon Shop?!",
  "store_id": "1",
  "sale_price_usd": 0.99,
  "normal_price_usd": 9.99,
  "savings_pct": 90.09,
  "deal_rating": 9.3,
  "metacritic_score": 75,
  "steam_rating_text": "Very Positive",
  "steam_rating_percent": 82,
  "thumb": "https://cdn.cloudflare.steamstatic.com/steam/apps/505050/capsule_sm_120.jpg",
  "deal_url": "https://www.cheapshark.com/redirect?dealID=8Qubu0dkEUuvUGaDYbxXIgPXpf1E7CVy6IIzQTsvlfI%3D",
  "price_history": [
    { "date": "2026-11-29", "price_usd": 0.99, "savings_pct": 90.09 }
  ],
  "updated_at": "2026-11-29T08:00:00Z"
}
```

### 4.2 `giveaways` (เกม PC แจกฟรีประจำวัน)
- **Unique Filter Key สำหรับ Upsert:** `{"giveaway_id": 525}`

```json
{
  "giveaway_id": 525,
  "title": "Example PC Game Giveaway",
  "description": "Get this PC game for free for a limited time.",
  "worth_usd": "$19.99",
  "platforms": "PC, Epic Games Store",
  "status": "Active",
  "end_date": "2026-12-05 23:59:59",
  "thumbnail": "https://www.gamerpower.com/offers/1/525/thumbnail.jpg",
  "claim_url": "https://www.gamerpower.com/open/example",
  "users_claimed": 1420,
  "updated_at": "2026-11-29T08:00:00Z"
}
```

### 4.3 `automation_logs` (บันทึกการทำงานของ Make.com แต่ละรอบ)
```json
{
  "scenario": "daily_sync",
  "status": "success",
  "fx_rate_thb": 33.93,
  "ran_at": "2026-11-29T08:00:00Z"
}
```

---

## 5. การแบ่งงานสำหรับกลุ่ม 3–4 คน

| บทบาท | หน้าที่รับผิดชอบหลัก | ผลงานที่รับผิดชอบ |
| :--- | :--- | :--- |
| **คนที่ 1: Database Lead (SQL + NoSQL)** | ตั้งค่า MongoDB Atlas + Snowflake (`GAME_DEALS_DB`), รัน `sql/schema.sql`, ดูแล `utils/db.py` และ `utils/db_sql.py` | ฐานข้อมูลทั้ง 2 ระบบพร้อมใช้ + ER Diagram & Document Schema |
| **คนที่ 2: Automation Lead (Make.com)** | ต่อและทดสอบ Make.com ทั้ง 3 Scenarios ให้คุยกับ Public APIs, Snowflake และ MongoDB | Make.com Scenarios ที่รันผ่าน + แจ้งเตือน Email/Discord เด้งจริง |
| **คนที่ 3: Frontend & Analytics (Streamlit)** | พัฒนา UI 4 หน้า (`app.py`, `1_Free_Giveaways.py`, `2_Market_Analytics.py`, `3_Wishlist_Alerts.py`) และกราฟ Plotly | เว็บแอปที่ดึง/ผสานข้อมูลจากทั้ง 2 ฐานข้อมูลได้ลื่นไหล |
| **คนที่ 4: Integration, Deploy & Slides** *(ถ้ามี 3 คนให้แบ่งช่วยกัน)* | ทดสอบ End-to-End, Deploy ขึ้น Streamlit Community Cloud, ทำสไลด์พรีเซนต์ + ซ้อม Live Demo | ลิงก์แอปออนไลน์ + สไลด์พรีเซนต์ 3–5 นาที |

---

## 6. แผนการทำงานตามปฏิทินจริง (29 พ.ย. – 6 ธ.ค. 18:00 น.)

| วันที่ | เป้าหมายหลัก | งานที่ต้องทำ | เกณฑ์ผ่าน (Definition of Done) |
| :---: | :--- | :--- | :--- |
| **29 พ.ย. (วันที่ 1)** | **Setup ฐานข้อมูล SQL + NoSQL** | ตั้งค่า MongoDB Atlas (`0.0.0.0/0`) + Snowflake (รัน `sql/schema.sql`) + สมัคร Make.com และต่อทั้ง 2 DB | - `test_apis.py` ผ่าน 4/4<br>- `test_mongodb.py` ผ่าน `PING: OK`<br>- `test_sql.py` เห็นครบ 5 ตารางใน Snowflake |
| **30 พ.ย. (วันที่ 2)** | **Make.com Scenario 1 (Daily Sync)** | สร้าง Scenario ดึง Frankfurter ลง Snowflake `FX_RATES`, CheapShark 25 ดีล ลง MongoDB `deals`, GamerPower <= 10 เกมฟรี ลง MongoDB `giveaways`, และ Log ลง `automation_logs` | - รันซ้ำไม่เบิ้ล<br>- ข้อมูลเข้าครบทั้ง Snowflake และ MongoDB<br>- เปิด Schedule วันละ 1 ครั้งทันที |
| **1 ธ.ค. (วันที่ 3)** | **Make.com Scenario 2 & 3 (Alerts & Webhook)** | เพิ่ม User + Wishlist ทดสอบใน Snowflake → สร้าง Scenario 2 (อ่าน SQL JOIN → เช็ค API → ส่งเมล → บันทึก `ALERT_HISTORY`) + สร้าง Scenario 3 Custom Webhook | - ได้รับอีเมล/Discord แจ้งเตือนจริง<br>- `ALERT_HISTORY` ใน Snowflake มี Log ขึ้น<br>- Webhook ตอบ `200 OK` |
| **2 ธ.ค. (วันที่ 4)** | **Streamlit UI ส่วนแสดงผลหลัก** | พัฒนา `app.py` (Hot Deals ผสานข้อมูล `deals` จาก MongoDB + `STORES`/`FX_RATES` จาก Snowflake) และ `pages/1_Free_Giveaways.py` | - เปิดเว็บเห็นดีลและเกมแจกฟรีครบ กรองร้านและงบเงินบาทได้ |
| **3 ธ.ค. (วันที่ 5)** | **Streamlit UI ส่วนกราฟ + CRUD + Webhook** | พัฒนา `pages/2_Market_Analytics.py` (Plotly Bar, Scatter, Price History) และ `pages/3_Wishlist_Alerts.py` (จัดการ User/Wishlist ใน Snowflake + ดู `ALERT_HISTORY` + ปุ่มยิง Make.com) | - เพิ่ม/ลบ User และ Wishlist ลง Snowflake จากหน้าเว็บได้<br>- กดปุ่มแล้ว Make.com ทำงานจริง |
| **4 ธ.ค. (วันที่ 6)** | **ทดสอบ End-to-End & Deploy** | จัดการ Edge Case (รูปเสีย/ค่า Null/Empty state), ตรวจ `.gitignore`, Deploy ขึ้น **Streamlit Community Cloud** พร้อมใส่ Secrets ทั้ง `MONGO_URI`, `SNOWFLAKE_*`, `MAKE_WEBHOOK_URL` | - เปิดใช้งานผ่านลิงก์เว็บออนไลน์ได้จริงจากเครื่องอื่น |
| **5 ธ.ค. (วันที่ 7)** | **ทำสไลด์ & ซ้อมเดโม** | เช็ค `price_history` สะสมหลายวัน, แคปภาพ Make.com + Snowflake Worksheet + MongoDB Atlas ใส่สไลด์, ซ้อมเดโม 3–5 นาที | - สไลด์ครบทั้ง 4 ข้อตามโจทย์ และซ้อมพูดลื่นไหล |
| **6 ธ.ค. (วันส่งงาน)** | **ตรวจความเรียบร้อย & พรีเซนต์** | ตรวจความพร้อมก่อน 18:00 น., ทดสอบแจ้งเตือนสดหน้าห้อง, ส่งลิงก์/โค้ด/สไลด์ | - ส่งมอบงานก่อนกำหนด 18:00 น. เรียบร้อย |

---

## 7. สคริปต์พรีเซนต์และ Live Demo (3–5 นาที)

1. **เกริ่นนำและสถาปัตยกรรม (30 วิ):** อธิบายโจทย์ปัญหาและเหตุผลที่ใช้ **Snowflake (SQL) + MongoDB (NoSQL)** แบ่งหน้าที่กัน
2. **เบื้องหลัง Make.com + 2 ฐานข้อมูล (1 นาที):**
   - เปิด Make.com โชว์ Scenario 1 ที่ส่งค่าเงินลง **Snowflake (`FX_RATES`)** และส่งดีลเกมลง **MongoDB (`deals` พร้อม `price_history[]`)**
   - เปิด **Snowflake (Snowsight)** และ **MongoDB Atlas** ให้ดูข้อมูลจริงคู่กัน
3. **หน้าเว็บ Streamlit (1.5 นาที):** โชว์หน้า Hot Deals ที่เอาข้อมูลจากทั้ง 2 ฐานข้อมูลมารวมกัน (กรองงบไม่เกิน 300 บาท คะแนน Steam 80%+), หน้าเกมแจกฟรี และหน้ากราฟ Plotly
4. **Live End-to-End Automation (1 นาที — ไคลแม็กซ์):**
   - เข้าหน้า Wishlist → เพิ่มรายการติดตามเกมที่ลดราคาอยู่จริง (บันทึกลง **Snowflake `WISHLIST_ALERTS`**)
   - กดปุ่ม **"เช็ค Wishlist และส่งแจ้งเตือนตอนนี้"** (ยิง Webhook ไป Make.com)
   - เปิดกล่องอีเมล/Discord ให้ดูแจ้งเตือนที่เด้งสดๆ + รีเฟรชหน้าเว็บโชว์ Log ที่ถูกบันทึกลง **Snowflake `ALERT_HISTORY`** ทันที!
