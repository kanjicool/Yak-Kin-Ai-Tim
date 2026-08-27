import random
from typing import Dict, Any, Tuple
from data.models import Product

class NutritionEngine:
    """
    Calculates estimated calories (kcal) and generates charming guilt-free burn tips
    for Swensen's Ice Cream products based on category, size, and flavor profile.
    """

    # Category base calories (estimated per serving)
    CATEGORY_BASE_KCAL = {
        "Scoop": 190,
        "Mini Quart": 520,
        "Quart": 980,
        "Sundae": 380,
        "Cake": 430,
        "Bingsu": 420,
        "Smoothie": 260,
        "Beverage": 210,
        "Highlight & Promotion": 360
    }

    # Flavor adjustment offsets
    FLAVOR_KCAL_OFFSET = {
        "ช็อกโกแลต": 45,
        "บราวนี่": 60,
        "คาราเมล": 50,
        "ทุเรียน": 40,
        "กาแฟ": 15,
        "ชาเขียว": 20,
        "มะม่วง": -35,
        "สตรอว์เบอร์รี": -30,
        "มะนาว": -45,
        "ผลไม้": -30,
        "โยเกิร์ต": -25
    }

    # Fun & encouraging burn activity suggestions
    BURN_TIPS = [
        ("เดินเล่นชิลๆ {minutes} นาทีก็เบิร์นหมดแล้ว ทานได้สบายใจไม่ต้องรู้สึกผิด! 🏃‍♂️🍦", 0.12),
        ("เต้น Cover เพลงโปรด {minutes} เพลง หรือหัวเราะกับเพื่อนแป๊บเดียวก็เบิร์นเกลี้ยง! 💃✨", 0.035),
        ("เดินช้อปปิ้งดูของในห้าง {minutes} นาที แคลอรี่ก็หายวับ ฟินได้เลย! 🛍️🍨", 0.15),
        ("ปั่นจักรยานรับลม {minutes} นาทีก็เบิร์นหมดพอดี ร่างกายต้องการของหวาน! 🚴‍♂️💨", 0.09),
        ("ร้องคาราโอเกะสุดเสียง {minutes} เพลง แคลอรี่ก็สลาย ทานต่อได้เลย! 🎤🎶", 0.04)
    ]

    def estimate_calories(self, product: Product) -> int:
        """Estimate calorie count (kcal) for a given product."""
        # 1. Base kcal from category
        base_kcal = self.CATEGORY_BASE_KCAL.get(product.category_en, 320)

        # 2. Adjust by flavor tags & name
        offset = 0
        search_text = f"{product.name_th} {' '.join(product.flavors)} {' '.join(product.taste_tags)}"
        for flavor, adj in self.FLAVOR_KCAL_OFFSET.items():
            if flavor in search_text:
                offset += adj
                break  # apply primary flavor offset

        # 3. Price-based scale (larger cakes/sets have higher kcal)
        if product.category_en == "Cake" and product.price > 450:
            offset += 60

        total_kcal = max(110, base_kcal + offset)
        return int(total_kcal)

    def get_burn_tip(self, kcal: int) -> str:
        """Generate a charming guilt-free exercise/activity tip for burning the calories."""
        template, rate = random.choice(self.BURN_TIPS)
        minutes = max(10, int(kcal * rate))
        return template.format(minutes=minutes)

    def get_nutrition_info(self, product: Product) -> Dict[str, Any]:
        """Return full nutrition and burn tip dictionary."""
        kcal = self.estimate_calories(product)
        burn_tip = self.get_burn_tip(kcal)
        is_low_cal = kcal <= 250

        return {
            "calories_kcal": kcal,
            "calorie_tag": f"🔥 ~{kcal} kcal",
            "burn_tip": burn_tip,
            "is_low_cal": is_low_cal
        }

# Global Instance
nutrition_engine = NutritionEngine()
