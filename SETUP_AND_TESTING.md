# 🛠️ คู่มือการติดตั้งและขั้นตอนการทดสอบระบบ (Setup & Testing Guide 2.0)
## โครงการ "yak kin ai-tim 2.0" (อยากกินไอติม) - Swensen's Ice Cream AI Recommendation

---

## 📋 สารบัญ
1. [ความต้องการของระบบ (Prerequisites)](#1-ความต้องการของระบบ-prerequisites)
2. [ขั้นตอนการติดตั้ง (Installation & Setup)](#2-ขั้นตอนการติดตั้ง-installation--setup)
3. [ขั้นตอนการเตรียมข้อมูล (Data Pipeline & BERT Indexing)](#3-ขั้นตอนการเตรียมข้อมูล-data-pipeline--bert-indexing)
4. [การติดตั้ง LINE Rich Menu](#4-การติดตั้ง-line-rich-menu)
5. [การเปิดใช้งานเซิร์ฟเวอร์ (Running Server)](#5-การเปิดใช้งานเซิร์ฟเวอร์-running-server)
6. [ขั้นตอนการทดสอบระบบ (Testing Procedures)](#6-ขั้นตอนการทดสอบระบบ-testing-procedures)
   - 6.1 [การรัน Automated Unit Tests (15 ข้อ)](#61-การรัน-automated-unit-tests-15-ข้อ)
   - 6.2 [การทดสอบผ่าน Python API Test Client](#62-การทดสอบผ่าน-python-api-test-client)
   - 6.3 [การทดสอบระบบสั่งซื้อจำลอง Checkout Web App](#63-การทดสอบระบบสั่งซื้อจำลอง-checkout-web-app)
   - 6.4 [การทดสอบเชื่อมต่อ LINE Webhook ด้วย Cloudflare Tunnel](#64-การทดสอบเชื่อมต่อ-line-webhook-ด้วย-cloudflare-tunnel)

---

## 1. ความต้องการของระบบ (Prerequisites)

* **Operating System**: Windows 10/11, macOS, หรือ Linux
* **Python Version**: Python 3.10 ขึ้นไป (แนะนำ Python 3.12)
* **RAM**: ขั้นต่ำ 4 GB (แนะนำ 8 GB สำหรับโหลดโมเดล BERT)
* **Disk Space**: ~1.5 GB

---

## 2. ขั้นตอนการติดตั้ง (Installation & Setup)

### 2.1 เข้าสู่โฟลเดอร์โปรเจกต์
```bash
cd d:\psu\AIE\4-1\241_351ModuleAIforSocialMedia\Assignment_1
```

### 2.2 ติดตั้ง Python Dependencies
```bash
pip install -r requirements.txt
pip install pillow
```

### 2.3 ตั้งค่า Environment Variables ในไฟล์ `.env`
```env
LINE_CHANNEL_SECRET=4fc8504d6032f3b580ffb5d6204a5907
LINE_CHANNEL_ACCESS_TOKEN=cq5IK0Gq1OpP+FcEdH01gbVm2n+cnFKWjIYB+LdrPwLsceQMEbbGl/jHBknF1IKIho1oTSdUbxpxxyJLfBfsJOyp1DGkgDizMhO8i5jirscylKn1II5UVYnMC7Oj73fVDPfcxHK4YJB7eZGeb5FYqAdB04t89/1O/w1cDnyilFU=
BERT_MODEL_NAME=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
```

---

## 3. ขั้นตอนการเตรียมข้อมูล (Data Pipeline & BERT Indexing)

รันคำสั่งเพื่อทำการ Scrape เมนูสดจาก Swensen's, ทำ Data Cleaning, บันทึกลง SQLite Database และคำนวณ BERT Embedding Index:

```bash
python run_scraper.py
```

### ผลลัพธ์ที่ได้:
1. `data/swensens.db`: ฐานข้อมูล SQLite เก็บรายการสินค้า 72 รายการพร้อม Index
2. `data/swensens_catalog.json`: ไฟล์ Snapshot แคตตาล็อก
3. `data/product_embeddings.pt`: ไฟล์แคช Vector Embeddings ของสินค้าทั้งหมด ทำให้การค้นหาความหมายทำได้เร็วใน ~30 ms

---

## 4. การติดตั้ง LINE Rich Menu

รันสคริปต์เพื่อสร้างภาพ Rich Menu 6 ช่องและอัปโหลดเปิดใช้งานเป็น Default ให้กับผู้ใช้ทุกคนใน LINE Bot:

```bash
python setup_rich_menu.py
```
> เมื่อสำเร็จจะขึ้นข้อความ `🎉 SUCCESS! Swensen's Rich Menu is now ACTIVE for all users!`

---

## 5. การเปิดใช้งานเซิร์ฟเวอร์ (Running Server)

เปิด Web Server สำหรับให้บริการ REST API, Checkout Web App และ LINE Webhook:

```bash
python run_server.py
```

* เซิร์ฟเวอร์จะเปิดทำงานที่ `http://localhost:5000`
* ตรวจสอบ Health Check: `http://localhost:5000/health`

---

## 6. ขั้นตอนการทดสอบระบบ (Testing Procedures)

### 6.1 การรัน Automated Unit Tests (15 ข้อ)
รันชุดทดสอบครอบคลุม Scraper, NLP Typo Engine, Randomizer, Find Similar, Flex JSON และ Checkout Web App:

```bash
pytest tests/ -v
```

#### ผลการทดสอบ: ผ่านครบ 100% (15/15 Passed):
* `test_flex_json.py`: ตรวจสอบ Flex Carousel Schema, Checkout Route และ Gachapon Card
* `test_nlp.py`: ทดสอบความแม่นยำ Intent (>96%), การแก้คำพิมพ์ผิด (`ช็อค`, `สตอเบอรี่`), และการสกัดแคลอรี่/อารมณ์
* `test_randomizer.py`: ทดสอบจำนวน Top-5, การไม่สุ่มซ้ำ (Anti-Repeat) และฟังก์ชัน **Find Similar**
* `test_scraper.py`: ตรวจสอบความครบถ้วนของข้อมูลสินค้า รูปภาพ CDN และความถูกต้องของฐานข้อมูล

---

### 6.2 การทดสอบผ่าน Python API Test Client
```bash
python test_api_client.py
```
จะทำการทดสอบ End-to-End Simulation:
1. Health Check
2. Typo-Tolerant Search (*"อยากกินเค้กช็อคโกแลต ไม่เกิน 450 บาท"*)
3. Guilt-Free Low Calorie Search (*"ขอไอติมแคลน้อย ไม่อ้วน"*)
4. Webhook Gachapon Fortune (*"หมุนตู้กาชาปองไอติม"*)

---

### 6.3 การทดสอบระบบสั่งซื้อจำลอง (Checkout Web App)
เปิดเบราว์เซอร์แล้วไปที่:
```text
http://localhost:5000/checkout/1
```
* **Step 1**: ปักหมุดเลือกที่อยู่จัดส่งบนแผนที่ Leaflet.js Interactive Map, ลากหมุดเปลี่ยนพิกัดได้, หรือกด *"📍 ใช้ตำแหน่งปัจจุบันของฉัน (GPS)"*
* **Step 2**: กดชำระเงิน จะแสดง PromptPay QR Code พร้อมตัวเลขนับถอยหลัง 5 วินาที
* **Step 3**: แสดงใบเสร็จรับเงิน `#SW-XXXXX` และแอนิเมชันติดตามสถานะไรเดอร์

---

### 6.4 การทดสอบเชื่อมต่อ LINE Webhook ด้วย Cloudflare Tunnel

1. เปิด Terminal ใหม่แล้วรันคำสั่ง Cloudflare Tunnel:
   ```bash
   cloudflared tunnel --url http://localhost:5000
   ```
2. สังเกต URL ที่ได้ใน Terminal เช่น:
   ```text
   https://xxxx-xxxx-xxxx.trycloudflare.com
   ```
3. นำ URL ที่ได้ไปใส่ใน **[LINE Developers Console](https://developers.line.biz/)** $\rightarrow$ **Messaging API** $\rightarrow$ **Webhook settings**:
   ```text
   https://xxxx-xxxx-xxxx.trycloudflare.com/callback
   ```
4. กดปุ่ม **Update** และเปิดสวิตช์ **Use webhook** เป็น **Enabled (สีเขียว)**
5. กดปุ่ม **Verify** $\rightarrow$ จะขึ้น **Success (200 OK)**
6. เปิดแอป LINE คุยกับบอท `@465ljozf` (yak kin ai-tim) ได้ทันที! 🍦📱✨
