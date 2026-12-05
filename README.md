อิงครัต สุวรรณสินธุ์ (6820412002)
ตรียุทธ วรรณพิรุณ (6820422013)
ชวนันท์ กลยนี (6820422021)
ธนัตถ์กัญจน์ พณนันท์ (6820422026)
# PC Game Deals, Free Giveaways & Wishlist Alert Tracker


Deal Alert! เป็นแพลตฟอร์มสำหรับรวบรวมและติดตามข้อมูลโปรโมชั่นเกม PC จากร้านค้าออนไลน์มากกว่า 20 แห่ง เพื่อช่วยให้ผู้ใช้งานสามารถค้นหาเกมที่กำลังลดราคา ตรวจสอบเกมที่เปิดให้ดาวน์โหลดฟรี และติดตามการเปลี่ยนแปลงของราคาเกมได้ภายในแพลตฟอร์มเดียว

Deal Alert! มีความสามารถในการแปลงราคาจากสกุลเงินต่างประเทศเป็นเงินบาทโดยอัตโนมัติ พร้อมทั้งแสดงประวัติการเปลี่ยนแปลงของราคาเกมในรูปแบบกราฟ เพื่อช่วยให้ผู้ใช้งานวิเคราะห์แนวโน้มราคาและตัดสินใจซื้อเกมได้อย่างเหมาะสม นอกจากนี้ ผู้ใช้งานยังสามารถเพิ่มเกมที่สนใจลงใน Wishlist และกำหนดราคาเป้าหมาย เพื่อให้ระบบแจ้งเตือนเมื่อเกมมีราคาลดลงถึงระดับที่ต้องการ

แพลตฟอร์มนี้นำเทคโนโลยีด้าน Data Analytics, Database Management และ Workflow Automation มาประยุกต์ใช้ร่วมกัน โดยใช้ Streamlit ในการพัฒนาส่วนติดต่อผู้ใช้งาน, Plotly สำหรับการแสดงผลข้อมูลเชิงวิเคราะห์, Snowflake สำหรับจัดเก็บข้อมูลเชิงสัมพันธ์, MongoDB Atlas สำหรับจัดเก็บข้อมูลเกมและประวัติราคา และ Make.com สำหรับจัดการกระบวนการดึงข้อมูลและส่งการแจ้งเตือนแบบอัตโนมัติ

เป้าหมายของโครงการคือการสร้างระบบที่ช่วยให้ผู้ใช้งานเข้าถึงข้อมูลโปรโมชั่นเกมได้สะดวก รวดเร็ว และเป็นระบบมากขึ้น รวมถึงแสดงให้เห็นถึงการประยุกต์ใช้เทคโนโลยีหลายด้านในการพัฒนาแพลตฟอร์มจัดการและวิเคราะห์ข้อมูลในรูปแบบอัตโนมัติ

---


<img width="1536" height="1024" alt="Image (2)" src="https://github.com/user-attachments/assets/a2afd677-0bf9-4cb0-9801-911124a204ba" />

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
## System Design


### 1. การเชื่อมต่อ API ของเเต่ละข้อมูล 
CheapShark API-สำหรับดึงข้อมูลราคาและโปรโมชันส่วนลดเกม PC จากหลายร้านค้า เช่น Steam, GreenManGaming และ Fanatical

GamerPower API-ใช้งานได้ฟรีสำหรับดึงข้อมูลเกมแจกฟรี

Frankfurter API-เป็นบริการ API อัตราแลกเปลี่ยนฟรีที่เปิดให้ใช้งาน

### 2. ทดสอบเชื่อมต่อ NoSQL (MongoDB Atlas)
เป็นฐานข้อมูลหลักฝั่ง NoSQL ของระบบ ทำงานคู่กับ Snowflake (SQL) และข้อมูลจาก Public APIs (เช่น ข้อมูลร้านค้าเกมที่เห็นในตารางก่อนหน้านี้) เพื่อรองรับข้อมูลที่โครงสร้างไม่คงที่หรือมาจากหลายแหล่ง

### 3. ทดสอบเชื่อมต่อและสร้าง 5 ตาราง SQL (Snowflake)
```powershell
& "D:\5001 project\.venv\Scripts\python.exe" "D:\5001 project\scripts\test_sql.py" --init
```

### 4. เปิดหน้าเว็บ Streamlit
```powershell
cd "D:\5001 project"& "D:\5001 project\.venv\Scripts\streamlit.exe" run "D:\5001 project\app.py"
```

---

## เอกสารอ้างอิงภายในโปรเจค
- [แผนแม่บทโปรเจค (Snowflake + MongoDB) และแผนรายวัน](docs/PROJECT_PLAN.md)
- [คู่มือปฏิบัติงานขั้นตอนที่ 1 (MongoDB + Snowflake + Make.com)](docs/DAY1_SETUP_GUIDE.md)
- [คู่มือสร้าง Scenarios ใน Make.com](docs/MAKE_BLUEPRINT_GUIDE.md)
- [SQL Schema (5 ตาราง Snowflake)](sql/schema.sql)
