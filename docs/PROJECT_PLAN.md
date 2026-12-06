# แผนแม่บท Final Project: PC Game Deals, Free Giveaways & Wishlist Alert Tracker

> **รายละเอียดโจทย์ Final Project:**
> - **ข้อกำหนดทางเทคนิค (ครบทั้ง 4 ข้อและตรงกับเนื้อหาที่เรียนในวิชา):**
>   1. **Streamlit (User Interface)** — Web App 4 หน้า พร้อมกราฟและฟอร์มโต้ตอบ
>   2. **Automation (Workflow/Task Execution)** — **Make.com**
>   3. **SQL Database** — **Snowflake** 
>   4. **NoSQL Database** — **MongoDB Atlas**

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
