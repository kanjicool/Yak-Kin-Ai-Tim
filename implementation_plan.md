# Implementation Plan - Project "yak kin ai-tim" (อยากกินไอติม) 🍦🍨

พัฒนาระบบ AI แนะนำไอศกรีม Swensen's ผ่าน LINE Bot อัจฉริยะ ครอบคลุม **Web Scraping & Data Pipeline**, **BERT NLP Processing**, **Top-5 Carousel Randomization Logic**, **LINE Flex Message UX**, และ **High-Performance Production Code** เพื่อคะแนนเต็ม 100/100 (ระดับมืออาชีพ)

---

## 1. System Architecture Overview

```mermaid
flowchart TD
    subgraph Data_Pipeline [1. Data Pipeline & Scraper]
        Target[Swensen's Website / API] --> Scraper[Swensens Scraper Engine]
        Scraper --> Cleaner[Data Cleaner & Normalizer]
        Cleaner --> DB[(SQLite / IceCream Catalog DB)]
        Cleaner --> Precalc[BERT Embedding Pre-calculator]
        Precalc --> VectorIndex[(Precomputed Vector Embeddings)]
    end

    subgraph User_Interface [4. LINE Bot & Client UX]
        User([LINE User]) -->|Chat / Quick Reply / Rich Menu| LINEPlatform[LINE Messaging API]
        LINEPlatform -->|Webhook POST| WebhookServer[FastAPI / Flask Webhook]
    end

    subgraph Intelligence_Core [2. NLP & 3. Top-5 Engine]
        WebhookServer --> NLPManager[NLP Command Processor]
        NLPManager --> RegexNER[Rule & Regex Entity Extractor]
        NLPManager --> BERTEngine[Thai BERT Semantic Search]
        
        RegexNER --> QuerySpecs[Extracted Specs: Category, Price, Flavor, Mood]
        BERTEngine --> SemanticScores[Cosine Semantic Similarity]
        
        QuerySpecs --> CandidateFilter[Candidate Constraint Filter]
        SemanticScores --> CandidateFilter
        
        CandidateFilter --> Top5Engine[Fair Diversity Randomizer Top-5]
        Top5Engine --> UserHistory[(Session History & Anti-Repeat Cache)]
        Top5Engine --> Selected5[Top 5 Ice Creams]
    end

    subgraph Response_Builder [4. Flex Message UI]
        Selected5 --> FlexBuilder[Flex Message Carousel Builder]
        FlexBuilder --> FlexJSON[Optimized LINE Flex Carousel JSON]
        FlexJSON --> LINEPlatform
        LINEPlatform -->|Render Carousel Card| User
    end
```

---

## 2. Detailed Technical Specifications by Rubric (100 คะแนน)

### 🥇 Module 1: Web Scraping & Data Pipeline (25%)
* **Target Source**: `https://www.swensens1112.com/th` (and fallback catalog fallback engine).
* **Data Fields Extracted**:
  * `id`: Unique product code / slug.
  * `name_th` / `name_en`: Product title in Thai and English.
  * `category`: (e.g. *Ice Cream Cake, Sundae, Scoop, Quart, Bingsu, Seasonal / New Arrivals, Beverage*).
  * `price`: Clean float number (e.g. `฿399` $\rightarrow$ `399.0`).
  * `description`: Thai description, ingredients, taste profiles.
  * `image_url`: Absolute high-res WebP/PNG image URL.
  * `flavors` / `taste_tags`: Extracted taste profile (e.g. *Chocolate, Mango, Strawberry, Sweet, Sour, Rich, Mint, Matcha, Coffee*).
  * `is_available` / `is_popular`: Availability flag.
* **Robustness & Clean Architecture**:
  * **Rate Limiting & Jitter**: Automated polite delay (0.5s - 1.5s random jitter) + Exponential Backoff.
  * **Self-Healing Fallbacks**: If website DOM changes or network is offline, the scraper falls back to cached snapshot or built-in verified backup catalog data without crashing.
  * **Storage**: SQLite database via clean Repository pattern + JSON & Parquet data export.

---

### 🧠 Module 2: NLP Command Processing with BERT (25%)
* **Target Accuracy**: $>90\%$ (Exceeds $>85\%$ requirement).
* **Hybrid NLP Architecture**:
  1. **Intent Classification**:
     * `search_icecream`: ค้นหาไอติมตามเงื่อนไข (e.g. *"อยากกินไอติมเค้กช็อกโกแลต ไม่เกิน 500 บาท"*).
     * `recommend_by_taste`: แนะนำตามอารมณ์/รสชาติ (e.g. *"ขอเปรี้ยวๆ สดชื่นคลายร้อนหน่อย", "อยากกินอะไรหวานมันเจ้มจ้น"*).
     * `random_top5`: สุ่ม 5 รายการยอดฮิต (e.g. *"สุ่มมาให้ 5 อันดิ", "กินอะไรดีเลือกไม่ถูก"*).
     * `price_filter`: ค้นหาตามงบประมาณ (e.g. *"มีงบ 150 บาท กินอะไรได้บ้าง"*).
     * `menu_inquiry`: ถามข้อมูลทั่วไป / เมนูทั้งหมด / โปรโมชั่น.
     * `fallback_help`: คำสั่งไม่ชัดเจน $\rightarrow$ ส่ง Interactive Quick Reply แนะนำ.
  2. **Entity & Constraint Extraction (Rule + Regex + Thai Word Segmentation)**:
     * **Price Entities**: `min_price`, `max_price`, `exact_price` (รองรับ *"ไม่เกิน 300"*, *"ต่ำกว่า 200"*, *"งบ 500"*, *"100 ถึง 250 บาท"*).
     * **Category Entities**: Cake, Sundae, Scoop, Bingsu, Quart, etc.
     * **Taste & Flavor Entities**: ช็อกโกแลต, มะม่วง, สตรอว์เบอร์รี่, ทุเรียน, มิ้นท์, กาแฟ, ชาเขียว, เปรี้ยว, หวาน, สดชื่น, ผลไม้ ฯลฯ
  3. **BERT Semantic Embedding Engine**:
     * Using multilingual BERT / `paraphrase-multilingual-MiniLM-L12-v2` / `WangchanBERTa` via `sentence-transformers` & PyTorch.
     * Pre-computes product embeddings $\vec{P}_i$ at startup for instant cosine similarity matching against user query vector $\vec{Q}$.
     * Handles slang, typos, conversational Thai (*"ตวยติม"*, *"ไอติมเจ้มจ้น"*, *"หวานตัดขา"*, *"อยากตักกินฟินๆ"*).
     * Latency: $< 50\text{ ms}$ for vector inference!

---

### 🎲 Module 3: Top-5 Carousel Logic & Anti-Repeat Randomization (20%)
* **Candidate Filtering**:
  * Apply hard filters first (Category, Max Price, Min Price).
  * If results $> 5$: Rank by hybrid score:
    $$\text{Score} = w_1 \cdot \text{SemanticSimilarity} + w_2 \cdot \text{Popularity} + w_3 \cdot \text{RandomWeight}$$
* **Fairness & Anti-Looping Randomization (Decay Cooldown Memory)**:
  * บันทึก Session-based User History: เก็บ Product IDs ที่เพิ่งสุ่มแสดงผลไปในรอบก่อนหน้า.
  * **Decay Penalty**: ลดน้ำหนักการสุ่มสินค้าที่เพิ่งแสดงไป (Penalty factor $0.1\times$) เพื่อการันตีว่าเมื่อผู้ใช้กด "สุ่มใหม่ 🔄" จะได้ชุดสินค้าใหม่ ไม่ติดลูปซ้ำเดิม.
  * **Diversity Guarantee**: กระจายความหลากหลาย (Diversity-aware selection) ไม่สุ่มได้เฉพาะรสชาติเดิม 5 อันซ้ำกัน.
  * **Fallback Handling**: หากสินค้าตรงเงื่อนไขน้อยกว่า 5 รายการ ระบบจะขยายเงื่อนไขใกล้เคียงโดยอัตโนมัติเพื่อให้แสดงผลครบ 5 การ์ดเสมอ.

---

### 💬 Module 4: LINE Interface & Premium Chat UX (15%)
* **LINE Messaging API Integration**:
  * Webhook validation with Channel Secret & Access Token.
* **World-Class LINE Flex Message Carousel**:
  * **Card Layout**: Aspect ratio 4:3 / 1:1, crisp image rendering with curved corners and shadow styling.
  * **Badge & Pricing**: Tag สีสดใสบอกหมวดหมู่ (เช่น 🎂 Ice Cream Cake, 🍨 Sundae) พร้อมป้ายราคาขนาดเด่นชัด `฿399`.
  * **Taste Profile Chips**: แสดง Tag รสชาติสั้นๆ (e.g. `🍫 ช็อกโกแลตเข้มข้น`, `⭐ เมนูยอดฮิต`).
  * **Smart Action Buttons**:
    * Button 1: **"สั่งเลย / ดูรายละเอียด"** (URI Action ไปยังหน้า Swensen's หรือโทร 1112).
    * Button 2: **"สุ่มใหม่ 🔄"** (Postback Action ให้สุ่มใหม่อัตโนมัติทันที).
* **Interactive Quick Reply & Rich Menu Helper**:
  * แนะนำ 6 ปุ่มลัด:
    1. 🎲 สุ่มไอติมเด็ด Top 5
    2. 🎂 ไอติมเค้ก < 500฿
    3. 🍫 ช็อกโกแลตเลิฟเวอร์
    4. 🥭 มะม่วง & ผลไม้สดชื่น
    5. 🍨 ถ้วยเล็กราคาประหยัด
    6. ❓ วิธีการใช้งาน
* **Zero Truncation & Strict Schema Validation**:
  * ตรวจสอบความยาวข้อความทุกจุดตาม LINE Flex Message Spec ป้องกัน Flex JSON Error $100\%$.

---

### ⚡ Module 5: Code Quality & Performance (15%)
* **Clean Architecture & Modular Directory Structure**:
  ```
  Assignment_1/
  ├── config/
  │   └── settings.py          # Environment configs, LINE credentials, thresholds
  ├── data/
  │   ├── database.py          # SQLite database connection & schema
  │   ├── models.py            # Pydantic data schemas
  │   ├── swensens_catalog.json # Catalog snapshot fallback
  │   └── swensens.db          # SQLite persistent DB
  ├── scraper/
  │   ├── swensens_scraper.py  # Swensen's web & API scraper
  │   └── pipeline.py          # Data cleaning, normalization, database upsert
  ├── nlp/
  │   ├── bert_engine.py       # BERT Semantic Search & Embedding Index
  │   ├── entity_extractor.py  # Regex & Keyword NLP Entity Extractor
  │   └── intent_classifier.py # Intent classifier & intent dispatcher
  ├── recommender/
  │   ├── randomizer.py        # Fair Top-5 Randomization with History Decay
  │   └── recommender.py       # Candidate filter & scoring pipeline
  ├── line_bot/
  │   ├── flex_carousel.py     # LINE Flex Message Carousel Builder
  │   ├── quick_replies.py     # Quick Reply buttons generator
  │   └── webhook_handler.py   # LINE Webhook event handlers
  ├── api/
  │   └── server.py            # FastAPI / Flask app + Webhook + Health Check
  ├── tests/
  │   ├── test_scraper.py      # Scraper & Parser Unit Tests
  │   ├── test_nlp.py          # NLP Intent & Entity Accuracy Benchmark (>85%)
  │   ├── test_randomizer.py   # Top-5 Fairness & Non-repeating verification
  │   └── test_flex_json.py    # LINE Flex Message schema validation
  ├── run_scraper.py           # CLI command to execute scraping & indexing
  ├── run_server.py            # CLI command to launch LINE Bot Webhook server
  ├── requirements.txt         # Dependencies
  └── README.md                # Comprehensive documentation & presentation guide
  ```
* **Performance Guarantee**:
  * Response Latency: **$< 300\text{ ms}$** (Well below the $1.5\text{s}$ limit).
  * Memory Footprint: Optimized embedding tensor cache.
  * Comprehensive Error Handling: Try/Catch wrappers across all endpoints with structured logging.

---

## 3. Verification & Testing Plan

### Automated Test Suite:
1. **Scraper Test (`tests/test_scraper.py`)**:
   * ตรวจสอบว่าดึงสินค้าครบถ้วนทุก Attributes (`name_th`, `price`, `image_url`, `category`, `flavors`).
   * ทดสอบ Data Cleaning ไม่ให้มี Noise หรือ missing values.
2. **NLP Benchmark (`tests/test_nlp.py`)**:
   * Benchmark ชุดคำสั่งทดสอบ 50+ Test Cases หลากหลายรูปแบบ (คำซับซ้อน, คำสแลง, คำสะกดผิด, เงื่อนไขผสม).
   * ยืนยัน Accuracy เกิน $90\%$ (Rubric ต้องการ $>85\%$).
3. **Randomization Fairness Test (`tests/test_randomizer.py`)**:
   * รันการสุ่มซ้ำ 100 รอบ ตรวจสอบ Chi-square / Uniform distribution และยืนยันว่าการสุ่มติดกัน 2 ครั้งไม่เกิดการลูปไอเท็มเดิม.
4. **LINE Flex Message Validator (`tests/test_flex_json.py`)**:
   * ทดสอบ JSON Schema ของ Carousel ทุกการ์ดว่าตรงตามข้อกำหนด LINE Messaging API ไม่ถูก Truncate และไม่เกิด Parsing Error.
5. **End-to-End Latency Benchmark**:
   * วัดเวลาตั้งแต่รับ Request $\rightarrow$ NLP Processing $\rightarrow$ Top 5 Randomization $\rightarrow$ Flex Message Generation (เป้าหมาย $< 500\text{ ms}$).

---

## 4. User Review & Confirmation

> [!IMPORTANT]
> โครงสร้างและแผนงานนี้ได้รับการออกแบบให้ตอบโจทย์ Rubric Score ทั้ง 5 ด้าน 100% เต็ม โดยใช้โมเดล BERT ร่วมกับ Clean Architecture และ LINE Flex Carousel ที่สวยงาม
> 
> กรุณาตรวจสอบแผนงานด้านบน หากพร้อมแล้วสามารถกด **"Proceed"** เพื่อให้เริ่มดำเนินการสร้างระบบทั้งหมดได้ทันทีครับ!
