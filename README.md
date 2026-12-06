อิงครัต สุวรรณสินธุ์ (6820412002)
ตรียุทธ วรรณพิรุณ (6820422013)
ชวนันท์ กลยนี (6820422021)
ธนัตถ์กัญจน์ พณนันท์ (6820422026)
# Deal Alert!
## PC Game Deals, Free Giveaways & Wishlist Alert Tracker


Deal Alert! เป็นแพลตฟอร์มสำหรับรวบรวมและติดตามข้อมูลโปรโมชั่นเกม PC จากร้านค้าออนไลน์มากกว่า 20 แห่ง เพื่อช่วยให้ผู้ใช้งานสามารถค้นหาเกมที่กำลังลดราคา ตรวจสอบเกมที่เปิดให้ดาวน์โหลดฟรี และติดตามการเปลี่ยนแปลงของราคาเกมได้ภายในแพลตฟอร์มเดียว

Deal Alert! มีความสามารถในการแปลงราคาจากสกุลเงินต่างประเทศเป็นเงินบาทโดยอัตโนมัติ พร้อมทั้งแสดงประวัติการเปลี่ยนแปลงของราคาเกมในรูปแบบกราฟ เพื่อช่วยให้ผู้ใช้งานวิเคราะห์แนวโน้มราคาและตัดสินใจซื้อเกมได้อย่างเหมาะสม นอกจากนี้ ผู้ใช้งานยังสามารถเพิ่มเกมที่สนใจลงใน Wishlist และกำหนดราคาเป้าหมาย เพื่อให้ระบบแจ้งเตือนเมื่อเกมมีราคาลดลงถึงระดับที่ต้องการ

แพลตฟอร์มนี้นำเทคโนโลยีด้าน Data Analytics, Database Management และ Workflow Automation มาประยุกต์ใช้ร่วมกัน โดยใช้ Streamlit ในการพัฒนาส่วนติดต่อผู้ใช้งาน, Plotly สำหรับการแสดงผลข้อมูลเชิงวิเคราะห์, Snowflake สำหรับจัดเก็บข้อมูลเชิงสัมพันธ์, MongoDB Atlas สำหรับจัดเก็บข้อมูลเกมและประวัติราคา และ Make.com สำหรับจัดการกระบวนการดึงข้อมูลและส่งการแจ้งเตือนแบบอัตโนมัติ

เป้าหมายของโครงการคือการสร้างระบบที่ช่วยให้ผู้ใช้งานเข้าถึงข้อมูลโปรโมชั่นเกมได้สะดวก รวดเร็ว และเป็นระบบมากขึ้น รวมถึงแสดงให้เห็นถึงการประยุกต์ใช้เทคโนโลยีหลายด้านในการพัฒนาแพลตฟอร์มจัดการและวิเคราะห์ข้อมูลในรูปแบบอัตโนมัติ





---
# DEAL Shock!!! เกมดีที่ลดราคามากมาย 

<img width="1907" height="902" alt="image" src="https://github.com/user-attachments/assets/fc3e45ed-d834-4d70-a209-057ccc244e1a" />

---
# สนุกกับเกมดี ที่แจกให้ทุกคนได้เล่นฟรีๆ  

<img width="1572" height="867" alt="image" src="https://github.com/user-attachments/assets/4d5897de-8a5d-40e2-ba80-245ffc18c83d" />

---
# ระบบวิเคราะห์ราคาที่ เพื่อช่วยให้ผู้ใช้งานวิเคราะห์แนวโน้มราคาและตัดสินใจซื้อเกมได้เอง
<img width="1577" height="847" alt="image" src="https://github.com/user-attachments/assets/69ceaa40-5abe-4d1c-99a5-30c26a866cd3" />

---
# ระบบตั้งราคาเพื่อไม่ให้พลาดราคาที่เราพอใจที่สุด
<img width="1567" height="777" alt="image" src="https://github.com/user-attachments/assets/cb5a0bf7-bb98-49ed-8efa-354aa5785d08" />

---

<img width="1376" height="768" alt="Image (3)" src="https://github.com/user-attachments/assets/c903a8c7-331e-437a-b08c-3a2cfcb50bc9" />

---
<img width="1376" height="768" alt="Image (4)" src="https://github.com/user-attachments/assets/b6e94036-78ba-482a-8b51-bda68a17fb58" />
<img width="1376" height="768" alt="Image (5)" src="https://github.com/user-attachments/assets/96a4a0ec-a31b-4bbb-9d92-1c40cb859a5f" />

---

### เหตุผลในการใช้ทั้ง SQL (Snowflake) และ NoSQL (MongoDB) ร่วมกัน

| ฐานข้อมูล | เก็บข้อมูลส่วนไหน | เหตุผลทางสถาปัตยกรรม |
| :--- | :--- | :--- |
| **SQL (Snowflake)** | `USERS`, `STORES`, `WISHLIST_ALERTS`, `ALERT_HISTORY`, `FX_RATES` | ข้อมูลผู้ใช้ เงื่อนไขแจ้งเตือน และประวัติการส่งมีโครงสร้างตายตัว ต้องใช้ Primary Key / Foreign Key รักษาความสัมพันธ์ (`JOIN`, `MERGE`, `GROUP BY`) และรองรับการวิเคราะห์เชิงตาราง (Data Warehouse) |
| **NoSQL (MongoDB Atlas)** | `deals`, `giveaways`, `automation_logs` | ข้อมูลจากหลายเว็บภายนอกมีโครงสร้างฟิลด์ไม่เท่ากัน (เช่น `deals` มี `steamRatingText`/`metacriticScore` ส่วน `giveaways` มี `worth_usd`/`platforms`) และ `deals` ต้องเก็บ `price_history[]` แบบ Nested Array เพื่อวิเคราะห์ราคาย้อนหลังโดยไม่ต้อง Join หลายตาราง |

---
## แหล่งข้อมูลสาธารณะจากหลายเว็บ (Public APIs — ฟรี 100% ไม่ต้องใช้ API Key)
| แหล่งข้อมูล | Endpoint URL | ปลายทางในฐานข้อมูล |
| :--- | :--- | :--- |
| **CheapShark (Deals)** | `https://www.cheapshark.com/api/1.0/deals?pageSize=25&sortBy=Deal%20Rating&onSale=1` | MongoDB (`deals`) |
| **CheapShark (Stores)** | `https://www.cheapshark.com/api/1.0/stores` | Snowflake (`STORES`) |
| **GamerPower** | `https://www.gamerpower.com/api/giveaways?platform=pc&type=game` | MongoDB (`giveaways`) |
| **Frankfurter** | `https://api.frankfurter.app/latest?from=USD&to=THB` | Snowflake (`FX_RATES`) |

---
## การออกแบบฐานข้อมูล SQL (Snowflake: `GAME_DEALS_DB.PUBLIC` — 5 ตาราง)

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
## การออกแบบฐานข้อมูล NoSQL (MongoDB Atlas: `game_deals_db` — 3 Collections)
###  `deals` (ดีลเกมลดราคา + ประวัติราคาย้อนหลัง)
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

###  `giveaways` (เกม PC แจกฟรีประจำวัน)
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

###  `automation_logs` (บันทึกการทำงานของ Make.com แต่ละรอบ)
```json
{
  "scenario": "daily_sync",
  "status": "success",
  "fx_rate_thb": 33.93,
  "ran_at": "2026-11-29T08:00:00Z"
}
```
---

## เอกสารอ้างอิงภายในโปรเจค
- [แผนแม่บทโปรเจค (Snowflake + MongoDB) และแผนรายวัน](docs/PROJECT_PLAN.md)
- [คู่มือปฏิบัติงานขั้นตอนที่ 1 (MongoDB + Snowflake + Make.com)](docs/DAY1_SETUP_GUIDE.md)
- [คู่มือสร้าง Scenarios ใน Make.com](docs/MAKE_BLUEPRINT_GUIDE.md)
- [SQL Schema (5 ตาราง Snowflake)](sql/schema.sql)
