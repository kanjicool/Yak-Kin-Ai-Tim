import re
from typing import Dict, Any, List, Optional
from data.models import QueryEntities

class EntityExtractor:
    def __init__(self):
        # Comprehensive Thai Typo & Slang Normalizer Dictionary
        self.typo_map = [
            # Chocolate typos
            (r"\b(?:ช็อคโกแลต|ช็อค|ชอคโกแลต|ชอค|ช็อกโกแล็ต|ช้อค|ชอกโกแลต|ช้อก)\b", "ช็อกโกแลต"),
            (r"(?:ช็อคโกแลต|ช็อค|ชอคโกแลต|ชอค|ช็อกโกแล็ต|ช้อค)", "ช็อกโกแลต"),
            # Strawberry typos
            (r"\b(?:สตอเบอรี่|สตอเบอร์รี่|สตรอเบอรี่|สตรอเบอร์รี่|สตอ|สตรอว์เบอรี่)\b", "สตรอว์เบอร์รี"),
            (r"(?:สตอเบอรี่|สตอเบอร์รี่|สตรอเบอรี่|สตรอเบอร์รี่)", "สตรอว์เบอร์รี"),
            # Vanilla typos
            (r"\b(?:วนิลา|วานิลา|วนิลลา)\b", "วานิลลา"),
            (r"(?:วนิลา|วานิลา)", "วานิลลา"),
            # Matcha / Green tea typos
            (r"\b(?:มัจฉะ|มัทฉะ|ชาเขียวมัจฉะ)\b", "ชาเขียว"),
            # Bingsu typos
            (r"\b(?:บิงซุ|บิงซูว|บิงซูว์|ปิงซู)\b", "บิงซู"),
            # Cake typos
            (r"\b(?:เค้กไอติม|ไอติมเค้ก|ไอศกรีมเค้ก|เค้กกก|เค้กวันเกิด)\b", "เค้ก"),
            # Coconut typos
            (r"\b(?:กระทิ|มะพร้าวอ่อน)\b", "กะทิ"),
            # Durian typos
            (r"\b(?:ทุเรียนหมอนทอง|หมอนทอง)\b", "ทุเรียน"),
            # Blueberry typos
            (r"\b(?:บลูเบอรี่|บลูเบอรี)\b", "บลูเบอร์รี")
        ]

        # Price extraction regex patterns
        self.price_patterns = [
            # Range: 100-300 บาท or 100 ถึง 300 บาท
            (r"(\d+)\s*(?:-|ถึง|to)\s*(\d+)\s*(?:บาท|฿|baht)?", self._handle_price_range),
            # Max price: ไม่เกิน 500, ต่ำกว่า 300, งบ 200, ในราคา 150, < 400
            (r"(?:ไม่เกิน|ต่ำกว่า|น้อยกว่า|งบ|งบไม่เกิน|ราคาไม่เกิน|ราคาต่ำกว่า|ราคา|สูงสุด|ใครงบ|ไม่เกินงบ|ต่ำกว่างบ|<|<=)\s*(\d+)\s*(?:บาท|฿|baht)?", self._handle_max_price),
            # Min price: มากกว่า 200, ตั้งแต่ 100, > 100
            (r"(?:มากกว่า|ตั้งแต่|สูงกว่า|>|>=)\s*(\d+)\s*(?:บาท|฿|baht)?", self._handle_min_price),
            # Budget shorthand: งบ 300
            (r"งบ\s*(\d+)", self._handle_max_price),
            # Single price: 199 บาท
            (r"(\d+)\s*(?:บาท|฿|baht)", self._handle_max_price),
        ]

        # Category mapping dictionary
        self.category_keywords = {
            "Cake": ["เค้ก", "cake", "ไอศกรีมเค้ก", "ไอติมเค้ก", "เค้กไอติม", "เค้กวันเกิด", "ไอติมก้อนใหญ่"],
            "Quart": ["ควอท", "ควอร์ต", "quart", "มินิควอท", "mini quart", "ถัง", "กระปุก", "กลับบ้าน", "ตักกิน"],
            "Sundae": ["ซันเด", "ซันเดย์", "sundae", "ถ้วย", "ไอติมถ้วย"],
            "Scoop": ["สกู๊ป", "scoop", "ก้อน", "ลูก"],
            "Bingsu": ["บิงซู", "bingsu", "น้ำแข็งใส"],
            "Smoothie": ["สมูทตี้", "smoothie", "ปั่น", "เครื่องดื่ม", "น้ำปั่น"],
            "Highlight & Promotion": ["โปร", "โปรโมชัน", "โปรโมชั่น", "promotion", "1แถม1", "1 แถม 1", "ลดราคา", "เซ็ต", "set", "duo", "trio"]
        }

        # Flavor mapping dictionary
        self.flavor_keywords = {
            "ช็อกโกแลต": ["ช็อกโกแลต", "ช็อกโกแลตชิพ", "chocolate", "choc", "ฟัดจ์", "fudge", "โกโก้", "บราวนี่", "brownie", "ดาร์กช็อก", "ดาร์ก"],
            "วานิลลา": ["วานิลลา", "วนิลา", "vanilla"],
            "สตรอว์เบอร์รี": ["สตรอว์เบอร์รี", "สตรอเบอร์รี่", "strawberry", "สตรอว์เบอร์รี่"],
            "มะม่วง": ["มะม่วง", "mango", "อกร่องทอง"],
            "ทุเรียน": ["ทุเรียน", "durian", "หมอนทอง"],
            "ชาเขียว": ["ชาเขียว", "มัทฉะ", "matcha", "green tea"],
            "กาแฟ": ["กาแฟ", "coffee", "มอคค่า", "mocha", "ลาเต้", "latte", "เอสเปรสโซ"],
            "กะทิ / มะพร้าว": ["กะทิ", "มะพร้าว", "coconut", "ลอดช่อง", "ทองม้วน"],
            "มิ้นท์": ["มิ้นท์", "มิ้นต์", "mint", "peppermint"],
            "คุกกี้แอนด์ครีม": ["คุกกี้", "cookie", "cookies and cream", "โอรีโอ", "oreo"],
            "บลูเบอร์รี": ["บลูเบอร์รี", "blueberry", "เบอร์รี", "berry"],
            "องุ่นเคียวโฮ": ["องุ่น", "เคียวโฮ", "grape", "kyoho"],
            "ชีสเค้ก": ["ชีสเค้ก", "cheesecake", "ครีมชีส", "cream cheese"]
        }

        # Taste mapping dictionary
        self.taste_keywords = {
            "เปรี้ยวสดชื่น": ["เปรี้ยว", "สดชื่น", "คลายร้อน", "เปรี้ยวหวาน", "sour", "refresh", "ไม่เลี่ยน"],
            "หวานละมุน": ["หวาน", "ละมุน", "เนียนนุ่ม", "sweet"],
            "เข้มข้น": ["เข้มข้น", "เจ้มจ้น", "rich", "ดาร์ก", "สะใจ"],
            "กรุบกรอบ": ["กรอบ", "กรุบกรอบ", "crunchy", "crispy", "ถั่ว", "อัลมอนด์", "almond"],
            "หนึบหนับ": ["หนึบ", "หนึบหนับ", "โมจิ", "mochi", "เยลลี่", "jelly"]
        }

        # Low calorie / health keywords
        self.calorie_keywords = [
            "แคลน้อย", "แคลต่ำ", "กี่แคล", "แคลอรี่", "calorie", "calories", "kcal",
            "คุมน้ำหนัก", "ลดน้ำหนัก", "ไม่อ้วน", "กินแล้วไม่อ้วน", "ไม่อ้วนมาก", "healthy", "diet"
        ]

        # Mood & Occasion mapping
        self.mood_keywords = {
            "อกหัก / ปลอบใจ": ["อกหัก", "เศร้า", "ร้องไห้", "โดนทิ้ง", "ไม่สบายใจ", "ดาวน์"],
            "คลายร้อน / สดชื่น": ["ร้อน", "ร้อนมาก", "อากาศร้อน", "เหงื่อแตก", "สดชื่น", "กระหายน้ำ"],
            "ง่วงนอน / บูสต์พลัง": ["ง่วง", "ง่วงนอน", "ตาสว่าง", "เพลีย", "หมดพลัง", "อ่านหนังสือ"],
            "ฉลอง / ปาร์ตี้": ["ฉลอง", "วันเกิด", "สอบเสร็จ", "เลี้ยงเพื่อน", "ปาร์ตี้", "ครอบครัว", "หลายคน"]
        }

    def normalize_typos(self, text: str) -> str:
        """Fix common Thai typos and slang variations."""
        normalized = text
        for pattern, replacement in self.typo_map:
            normalized = re.sub(pattern, replacement, normalized, flags=re.IGNORECASE)
        return normalized

    def extract(self, query: str) -> QueryEntities:
        """Extract all structured entities from natural Thai/English user query with typo correction."""
        clean_q = query.strip().lower()
        normalized_q = self.normalize_typos(clean_q)
        entities = QueryEntities(raw_query=query)

        # 1. Extract Prices
        for pattern, handler in self.price_patterns:
            match = re.search(pattern, normalized_q)
            if match:
                handler(match, entities)
                break

        # Cheap shorthand (e.g. "ราคาถูก", "ประหยัด", "งบน้อย")
        if any(w in normalized_q for w in ["ถูกๆ", "ราคาถูก", "ประหยัด", "งบน้อย", "ไม่แพง"]):
            if entities.max_price is None:
                entities.max_price = 200.0

        # 2. Extract Category (check both raw & normalized)
        for cat_label, keywords in self.category_keywords.items():
            if any(kw in normalized_q or kw in clean_q for kw in keywords):
                entities.category = cat_label
                break

        # 3. Extract Flavor
        for flavor_label, keywords in self.flavor_keywords.items():
            if any(kw in normalized_q or kw in clean_q for kw in keywords):
                entities.flavor = flavor_label
                break

        # 4. Extract Taste
        for taste_label, keywords in self.taste_keywords.items():
            if any(kw in normalized_q or kw in clean_q for kw in keywords):
                entities.taste = taste_label
                break

        # 5. Extract Low Calorie / Health
        if any(kw in normalized_q for kw in self.calorie_keywords):
            entities.is_low_calorie = True

        # 6. Extract Mood & Occasion
        for mood_label, keywords in self.mood_keywords.items():
            if any(kw in normalized_q for kw in keywords):
                entities.mood = mood_label
                break

        # 7. Extract Keywords
        words = re.findall(r"[\w]+", normalized_q)
        entities.keywords = [w for w in words if len(w) > 1]

        return entities

    def _handle_price_range(self, match: re.Match, entities: QueryEntities):
        try:
            p1 = float(match.group(1))
            p2 = float(match.group(2))
            entities.min_price = min(p1, p2)
            entities.max_price = max(p1, p2)
        except Exception:
            pass

    def _handle_max_price(self, match: re.Match, entities: QueryEntities):
        try:
            entities.max_price = float(match.group(1))
        except Exception:
            pass

    def _handle_min_price(self, match: re.Match, entities: QueryEntities):
        try:
            entities.min_price = float(match.group(1))
        except Exception:
            pass

extractor = EntityExtractor()
