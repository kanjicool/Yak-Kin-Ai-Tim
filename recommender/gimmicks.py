import random
from typing import Dict, Any, List, Optional
from data.models import Product
from data.database import db
from recommender.nutrition import nutrition_engine

class GachaponFortuneEngine:
    """
    Simulates an interactive Ice Cream Gachapon machine and delivers daily fortune predictions
    covering Love, Career, and Happiness with Swensen's Ice Cream pairing.
    """

    FORTUNE_PREDICTIONS = [
        {
            "luck_level": "⭐⭐⭐⭐⭐ โชคดีระดับ Super Rare!",
            "love": "ความรักหวานชื่นเหมือนไซรัปคาราเมล คนโสดมีเกณฑ์เจอคนถูกใจในร้านของหวาน!",
            "work": "งานราบรื่น ไอเดียพุ่งกระฉูดเหมือนสายธารฟองดูว์!",
            "blessing": "ทานไอศกรีมถ้วยนี้แล้วพลังบวกจะเปล่งประกายตลอดทั้งวัน ✨"
        },
        {
            "luck_level": "⭐⭐⭐⭐ โชคดีระดับ Ultra Lucky!",
            "love": "เสน่ห์แรงดั่งสตรอว์เบอร์รีซันเดย์ ใครเห็นใครก็เอ็นดู!",
            "work": "โปรเจกต์ที่ติดขัดจะผ่านฉลุย เหมือนไอศกรีมที่ละลายในปากอย่างนุ่มนวล!",
            "blessing": "รับความสดชื่นเต็มพิกัด พร้อมลุยทุกเป้าหมาย 💪🍦"
        },
        {
            "luck_level": "⭐⭐⭐⭐ โชคลาภสดใส อารมณ์ดี!",
            "love": "คนมีคู่รักกันเหนียวแน่นเหมือน Sticky Chewy Chocolate!",
            "work": "มีโอกาสได้รับข่าวดีเรื่องเงินทอง หรือได้รับของฝากแสนอร่อย!",
            "blessing": "ความหวานจะช่วยชาร์จพลังกายและพลังใจให้พร้อมลุย 🍨💖"
        }
    ]

    LUCKY_PROMO_CODES = [
        "SW-LUCKY-2026",
        "SWEET-DELIGHT-1112",
        "TOPPING-MAGIC-99",
        "HAPPY-SUNDAE-FREE"
    ]

    def roll_gachapon(self) -> Dict[str, Any]:
        """Draw 1 random lucky ice cream item with full fortune prediction and lucky code."""
        all_products = db.get_all_products()
        if not all_products:
            # Fallback mock item
            selected_product = Product(
                id=1,
                name_th="สติ๊กกี้ ชูวี่ ช็อกโกแลต แฟนตาซี",
                name_en="Sticky Chewy Chocolate Fantasy",
                category_th="ซันเด",
                category_en="Sundae",
                price=169.0,
                description="ไอศกรีมช็อกโกแลตเข้มข้นพร้อมวิปครีมและเชอร์รี่",
                image_url="https://cdn.swensens1112.com/public/images/products/SW/Apr26/111000624_StickyChewyFantasy.png",
                flavors=["ช็อกโกแลต"],
                taste_tags=["เข้มข้น"]
            )
        else:
            selected_product = random.choice(all_products)

        fortune = random.choice(self.FORTUNE_PREDICTIONS)
        lucky_code = random.choice(self.LUCKY_PROMO_CODES)
        nutrition = nutrition_engine.get_nutrition_info(selected_product)

        return {
            "product": selected_product,
            "luck_level": fortune["luck_level"],
            "love_fortune": fortune["love"],
            "work_fortune": fortune["work"],
            "blessing": fortune["blessing"],
            "lucky_code": lucky_code,
            "nutrition": nutrition
        }

# Global Gachapon Engine
gachapon_engine = GachaponFortuneEngine()
