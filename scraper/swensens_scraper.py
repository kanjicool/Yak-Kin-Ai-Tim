import json
import logging
import random
import re
import time
import urllib.request
from typing import List, Dict, Any, Optional
from config.settings import SWENSENS_MENU_API, SWENSENS_BASE_URL
from data.models import Product

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

class SwensensScraper:
    def __init__(self, menu_api: str = SWENSENS_MENU_API):
        self.menu_api = menu_api
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "th-TH,th;q=0.9,en-US;q=0.8,en;q=0.7",
            "Origin": "https://www.swensens1112.com",
            "Referer": "https://www.swensens1112.com/th"
        }

    def fetch_menu_data(self) -> Dict[str, Any]:
        """Fetch real-time menu data from Swensen's official backend API with polite delay & retries."""
        max_retries = 3
        delay = 1.0

        for attempt in range(1, max_retries + 1):
            try:
                # Polite jitter
                time.sleep(random.uniform(0.3, 0.8))
                logger.info(f"Fetching Swensen's menu from {self.menu_api} (Attempt {attempt}/{max_retries})...")
                req = urllib.request.Request(self.menu_api, headers=self.headers)
                with urllib.request.urlopen(req, timeout=15) as resp:
                    if resp.status == 200:
                        raw_data = resp.read().decode("utf-8")
                        res = json.loads(raw_data)
                        if res.get("success") and "data" in res:
                            logger.info("Successfully fetched Swensen's live menu payload.")
                            return res["data"]
            except Exception as e:
                logger.warning(f"Error fetching Swensen's menu on attempt {attempt}: {e}")
                time.sleep(delay)
                delay *= 2

        raise RuntimeError("Failed to fetch live menu data from Swensen's after multiple attempts.")

    def parse_products(self, data: Dict[str, Any]) -> List[Product]:
        """Extract and clean product attributes into strongly-typed Product models."""
        menus_by_cat = data.get("menusByCat", [])
        products_list: List[Product] = []
        seen_ids = set()

        # Known flavor keyword dictionary for automatic tagging
        flavor_keywords = {
            "ช็อกโกแลต": ["ช็อกโกแลต", "ช็อกโกแลตชิพ", "chocolate", "choc", "fudge", "ฟัดจ์", "โกโก้", "บราวนี่", "brownie"],
            "วานิลลา": ["วานิลลา", "vanilla", "วนิลา"],
            "สตรอว์เบอร์รี": ["สตรอว์เบอร์รี", "สตรอเบอร์รี่", "strawberry", "สตรอว์เบอร์รี่"],
            "มะม่วง": ["มะม่วง", "mango", "อกร่องทอง"],
            "ทุเรียน": ["ทุเรียน", "durian", "หมอนทอง"],
            "ชาเขียว": ["ชาเขียว", "มัทฉะ", "matcha", "green tea"],
            "กาแฟ": ["กาแฟ", "coffee", "มอคค่า", "mocha", "เอสเปรสโซ"],
            "กะทิ / มะพร้าว": ["กะทิ", "มะพร้าว", "coconut", "ลอดช่อง", "ทองม้วน"],
            "มิ้นท์": ["มิ้นท์", "มิ้นต์", "mint", "peppermint"],
            "คุกกี้แอนด์ครีม": ["คุกกี้", "cookie", "cookies and cream", "โอรีโอ", "oreo"],
            "บลูเบอร์รี": ["บลูเบอร์รี", "blueberry", "เบอร์รี", "berry", "ราสเบอร์รี"],
            "องุ่นเคียวโฮ": ["องุ่น", "เคียวโฮ", "grape", "kyoho"],
            "ชีสเค้ก": ["ชีสเค้ก", "cheesecake", "ครีมชีส", "cream cheese"]
        }

        taste_keywords = {
            "เปรี้ยวสดชื่น": ["เปรี้ยว", "สดชื่น", "sour", "refresh", "สมูทตี้", "smoothie", "ซอร์เบท์", "sorbet"],
            "หวานละมุน": ["หวาน", "ละมุน", "เนียนนุ่ม", "sweet", "smooth"],
            "เข้มข้น": ["เข้มข้น", "rich", "เจ้มจ้น", "ดาร์ก", "dark", "fudge"],
            "กรุบกรอบ": ["กรอบ", "กรุบกรอบ", "crispy", "crunchy", "เวเฟอร์", "อัลมอนด์", "almond", "ถั่ว"],
            "หนึบหนับ": ["โมจิ", "mochi", "หนึบ", "boba", "ไข่มุก"]
        }

        for cat_group in menus_by_cat:
            group_menus = cat_group.get("groupMenu", [])
            for group in group_menus:
                cat_th = self._clean_text(group.get("categoryName", "เมนูทั่วไป"))
                cat_en = self._clean_text(group.get("categoryNameEn", "General"))
                
                menus = group.get("menus", [])
                for item in menus:
                    item_id = item.get("itemId") or item.get("posItemId")
                    if not item_id or item_id in seen_ids:
                        continue
                    seen_ids.add(item_id)

                    name_th = self._clean_text(item.get("name", ""))
                    name_en = self._clean_text(item.get("nameEn", ""))
                    description = self._clean_text(item.get("description", ""))
                    image_url = item.get("imageUrl", "").strip()
                    price = float(item.get("price", 0))
                    is_available = bool(item.get("isAvailable", True))

                    # Combine text for attribute extraction
                    combined_text = f"{name_th} {name_en} {description} {cat_th} {cat_en}".lower()

                    # Extract flavors
                    extracted_flavors = []
                    for flavor_label, keywords in flavor_keywords.items():
                        if any(kw in combined_text for kw in keywords):
                            extracted_flavors.append(flavor_label)

                    # Extract taste profiles
                    extracted_tastes = []
                    for taste_label, keywords in taste_keywords.items():
                        if any(kw in combined_text for kw in keywords):
                            extracted_tastes.append(taste_label)

                    # Estimate base popularity
                    popularity = 1.0
                    if "โปรโมชัน" in name_th or "promotion" in name_en.lower():
                        popularity += 0.5
                    if "แถม" in name_th or "ลด" in name_th:
                        popularity += 0.3

                    product = Product(
                        id=item_id,
                        pos_id=item.get("posItemId"),
                        name_th=name_th,
                        name_en=name_en,
                        category_th=cat_th,
                        category_en=cat_en,
                        price=price,
                        description=description,
                        image_url=image_url,
                        is_available=is_available,
                        flavors=extracted_flavors,
                        taste_tags=extracted_tastes,
                        popularity_score=popularity
                    )
                    products_list.append(product)

        logger.info(f"Parsed and cleaned {len(products_list)} authentic Swensen's products.")
        return products_list

    @staticmethod
    def _clean_text(text: str) -> str:
        """Clean noise, extra whitespaces, and unescape characters."""
        if not text:
            return ""
        # Remove repeated whitespace and newlines
        text = re.sub(r"\s+", " ", text).strip()
        return text
