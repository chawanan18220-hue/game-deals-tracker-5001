# คู่มือการสร้าง Scenarios ใน Make.com (Polyglot: Snowflake SQL + MongoDB NoSQL)

เอกสารนี้เป็นพิมพ์เขียวสำหรับต่อบล็อกใน **Make.com** ทั้ง 3 Scenarios ให้ทำงานร่วมกับ **Snowflake (SQL)**, **MongoDB Atlas (NoSQL)** และ **Streamlit**

---

## Scenario 1: Daily Deals, Giveaways & FX Sync (ทำวันที่ 30 พ.ย.)

**เป้าหมาย:** ดึงข้อมูลประจำวันจาก 3 Public APIs ลงทั้ง **Snowflake (`FX_RATES`)** และ **MongoDB (`deals`, `giveaways`, `automation_logs`)** ใน Flow เดียวกัน

### โครงสร้าง Flow
```text
[HTTP: Frankfurter FX]
   │
   ▼
[Snowflake: Execute SQL (MERGE FX_RATES)]
   │
   ▼
[Router]
   ├── Branch A: [HTTP: CheapShark 25 Deals] -> [Iterator] -> [MongoDB: Update deals (Upsert + $addToSet)]
   ├── Branch B: [HTTP: GamerPower PC Games] -> [Iterator] -> [Filter: Active & Bundle <= 10] -> [MongoDB: Update giveaways (Upsert)]
   └── Branch C (ลำดับสุดท้าย): [MongoDB: Insert automation_logs]
```

### รายละเอียดการตั้งค่าแต่ละ Module

#### 1. Module 1: HTTP — Make a request (ดึงค่าเงิน USD → THB)
- **URL:** `https://api.frankfurter.app/latest?from=USD&to=THB`
- **Method:** `GET`
- **Parse response:** `Yes`

#### 2. Module 2: Snowflake — Execute a SQL query (บันทึกค่าเงินลง SQL `FX_RATES`)
ใช้คำสั่ง `MERGE INTO` ของ Snowflake เพื่ออัปเดตค่าเงินของวันนั้นโดยไม่ซ้ำ:
```sql
MERGE INTO GAME_DEALS_DB.PUBLIC.FX_RATES AS t
USING (
    SELECT TO_DATE('{{1.data.date}}') AS RATE_DATE, {{1.data.rates.THB}} AS USD_TO_THB
) AS s
ON t.RATE_DATE = s.RATE_DATE
WHEN MATCHED THEN
    UPDATE SET USD_TO_THB = s.USD_TO_THB, UPDATED_AT = CURRENT_TIMESTAMP()
WHEN NOT MATCHED THEN
    INSERT (RATE_DATE, USD_TO_THB, UPDATED_AT)
    VALUES (s.RATE_DATE, s.USD_TO_THB, CURRENT_TIMESTAMP());
```

#### 3. Module 3: Router → Branch A (CheapShark Deals → MongoDB)
1. **HTTP — Make a request:**
   - **URL:** `https://www.cheapshark.com/api/1.0/deals?pageSize=25&sortBy=Deal%20Rating&onSale=1`
   - **Method:** `GET`, **Parse response:** `Yes`
2. **Flow Control — Iterator:** เลือก Array `data[]`
3. **MongoDB — Update a Document:**
   - **Collection:** `deals`
   - **Filter:** `{"deal_id": "{{iterator.dealID}}"}`
   - **Upsert:** `Yes`
   - **Update:**
   ```json
   {
     "$set": {
       "deal_id": "{{iterator.dealID}}",
       "game_id": "{{iterator.gameID}}",
       "title": "{{iterator.title}}",
       "store_id": "{{iterator.storeID}}",
       "sale_price_usd": {{parseNumber(iterator.salePrice; ".")}},
       "normal_price_usd": {{parseNumber(iterator.normalPrice; ".")}},
       "savings_pct": {{round(parseNumber(iterator.savings; ".") * 100) / 100}},
       "deal_rating": {{parseNumber(iterator.dealRating; ".")}},
       "metacritic_score": {{ifempty(parseNumber(iterator.metacriticScore; "."); 0)}},
       "steam_rating_text": "{{iterator.steamRatingText}}",
       "steam_rating_percent": {{ifempty(parseNumber(iterator.steamRatingPercent; "."); 0)}},
       "thumb": "{{iterator.thumb}}",
       "deal_url": "https://www.cheapshark.com/redirect?dealID={{iterator.dealID}}",
       "updated_at": "{{formatDate(now; "YYYY-MM-DDTHH:mm:ss")}}Z"
     },
     "$addToSet": {
       "price_history": {
         "date": "{{formatDate(now; "YYYY-MM-DD")}}",
         "price_usd": {{parseNumber(iterator.salePrice; ".")}},
         "savings_pct": {{round(parseNumber(iterator.savings; ".") * 100) / 100}}
       }
     }
   }
   ```

#### 4. Router → Branch B (GamerPower Giveaways → MongoDB)
1. **HTTP — Make a request:**
   - **URL:** `https://www.gamerpower.com/api/giveaways?platform=pc&type=game`
   - **Method:** `GET`, **Parse response:** `Yes`
2. **Flow Control — Iterator:** เลือก Array `data[]`
3. **Filter (หลัง Iterator):**
   - `status` Equal to `Active` **AND** Bundle order position (`__IMTINDEX__`) Less than or equal to `10`
4. **MongoDB — Update a Document:**
   - **Collection:** `giveaways`
   - **Filter:** `{"giveaway_id": {{iterator.id}}}`
   - **Upsert:** `Yes`
   ```json
   {
     "$set": {
       "giveaway_id": {{iterator.id}},
       "title": "{{iterator.title}}",
       "description": "{{iterator.description}}",
       "worth_usd": "{{iterator.worth}}",
       "platforms": "{{iterator.platforms}}",
       "status": "{{iterator.status}}",
       "end_date": "{{iterator.end_date}}",
       "thumbnail": "{{iterator.thumbnail}}",
       "claim_url": "{{iterator.open_giveaway_url}}",
       "users_claimed": {{iterator.users}},
       "updated_at": "{{formatDate(now; "YYYY-MM-DDTHH:mm:ss")}}Z"
     }
   }
   ```

#### 5. Router → Branch C (บันทึกรายงานรอบรันลง MongoDB `automation_logs`)
- **MongoDB — Insert a Document:**
  - **Collection:** `automation_logs`
  ```json
  {
    "scenario": "daily_sync",
    "status": "success",
    "fx_rate_thb": {{1.data.rates.THB}},
    "ran_at": "{{formatDate(now; "YYYY-MM-DDTHH:mm:ss")}}Z"
  }
  ```

### การตั้งเวลา (Schedule)
- ตั้งเวลา **Every day** วันละ 1 ครั้ง (เช่น 08:00 น.) — ใช้ประมาณ ~42 ops/วัน (ตลอด 7 วันใช้ไม่ถึง 350 ops จากโควต้าฟรี 1,000 ops/เดือน)

---

## Scenario 2: Wishlist Price Drop Checker (ทำวันที่ 1 ธ.ค.)

**เป้าหมาย:** ดึงเงื่อนไข Wishlist จาก **Snowflake (`WISHLIST_ALERTS` JOIN `USERS`)** → ค้นหาราคาล่าสุดจาก CheapShark → ถ้าต่ำกว่าเป้า ส่ง Email/Discord → บันทึกลง **Snowflake (`ALERT_HISTORY` + `WISHLIST_ALERTS`)**

### ลำดับ Modules
1. **Trigger:** Schedule (ทุกวัน 08:15 น.) *หรือ* แชร์ Logic ผ่าน Webhook
2. **Snowflake — Execute a SQL query:**
   ```sql
   SELECT w.ALERT_ID, w.GAME_KEYWORD, w.TARGET_PRICE_USD, u.USERNAME, u.EMAIL
   FROM GAME_DEALS_DB.PUBLIC.WISHLIST_ALERTS w
   JOIN GAME_DEALS_DB.PUBLIC.USERS u ON w.USER_ID = u.USER_ID
   WHERE w.ACTIVE = TRUE;
   ```
3. **HTTP — Make a request:**
   - **URL:** `https://www.cheapshark.com/api/1.0/deals?title={{encodeURL(2.GAME_KEYWORD)}}&upperPrice={{2.TARGET_PRICE_USD}}&sortBy=Price&pageSize=1`
   - **Parse response:** `Yes`
4. **Filter (หลัง HTTP):** `length(3.data)` Greater than `0`
5. **Gmail — Send an Email** (หรือ **HTTP POST** ไป Discord Webhook):
   - **To:** `{{2.EMAIL}}`
   - **Subject:** `🔥 เกมใน Wishlist ลดราคา: {{3.data[1].title}} เหลือ ${{3.data[1].salePrice}}!`
   - **Body:** แจ้งชื่อผู้ใช้ `{{2.USERNAME}}`, ชื่อเกม, ราคาที่เจอ, ราคาเป้าหมาย, และลิงก์ `https://www.cheapshark.com/redirect?dealID={{3.data[1].dealID}}`
6. **Snowflake — Execute a SQL query (บันทึกประวัติแจ้งเตือน):**
   ```sql
   INSERT INTO GAME_DEALS_DB.PUBLIC.ALERT_HISTORY (ALERT_ID, MATCHED_TITLE, STORE_ID, MATCHED_PRICE_USD, DEAL_URL)
   VALUES (
     {{2.ALERT_ID}},
     '{{replace(3.data[1].title; "'"; "''")}}',
     '{{3.data[1].storeID}}',
     {{parseNumber(3.data[1].salePrice; ".")}},
     'https://www.cheapshark.com/redirect?dealID={{3.data[1].dealID}}'
   );
   ```
7. **Snowflake — Execute a SQL query (อัปเดตราคาล่าสุดใน Wishlist):**
   ```sql
   UPDATE GAME_DEALS_DB.PUBLIC.WISHLIST_ALERTS
   SET LAST_MATCHED_PRICE_USD = {{parseNumber(3.data[1].salePrice; ".")}},
       LAST_NOTIFIED_AT = CURRENT_TIMESTAMP()
   WHERE ALERT_ID = {{2.ALERT_ID}};
   ```

---

## Scenario 3: On-Demand Webhook Trigger จาก Streamlit (ทำวันที่ 1 ธ.ค.)

**เป้าหมาย:** รับคำสั่ง JSON จากปุ่มกดในหน้าเว็บ Streamlit (`MAKE_WEBHOOK_URL`) แล้วทำงานตาม `action`

### ลำดับ Modules
1. **Webhooks — Custom webhook:** คัดลอก URL ไปใส่ใน `.env` (`MAKE_WEBHOOK_URL=...`)
2. **Router** แยกตามค่า `action`:
   - **Route 1 (`action == "send_digest"`):**
     1. **MongoDB — Find Documents** (`deals`, Sort `savings_pct` DESC, Limit `5`)
     2. **Snowflake — Execute a SQL query:** `SELECT USD_TO_THB FROM GAME_DEALS_DB.PUBLIC.FX_RATES ORDER BY RATE_DATE DESC LIMIT 1;`
     3. **Tools — Text Aggregator:** รวม Top 5 ดีลพร้อมราคา USD และบาท
     4. **Gmail / Discord:** ส่งสรุปไปยัง `{{webhook.recipient_email}}`
     5. **Webhooks — Webhook response:** Status `200`, Body `{"status": "ok", "message": "Digest sent"}`
   - **Route 2 (`action == "check_wishlist"`):**
     - รัน Logic เดียวกับ Scenario 2 เพื่อเช็ค Wishlist สดจากหน้าเว็บ แล้วตอบ Webhook Response `200`
   - **Route 3 (`action == "ping"`):**
     - **Webhooks — Webhook response:** Status `200`, Body `{"status": "ok", "message": "Make.com Webhook connected!"}`
