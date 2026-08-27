import json
import logging
import urllib.parse
from typing import Dict, Any, List, Optional, Union
import os
import requests
from config.settings import LINE_CHANNEL_SECRET, LINE_CHANNEL_ACCESS_TOKEN
from nlp.intent_classifier import classifier
from recommender.recommender import recommender
from recommender.gimmicks import gachapon_engine
from line_bot.flex_carousel import build_top5_carousel_flex, build_gachapon_flex
from line_bot.quick_replies import get_default_quick_replies, get_welcome_flex_message

logger = logging.getLogger(__name__)

def generate_conversational_text(nlp_result, top5_result) -> str:
    """Generate dynamic, friendly, and empathetic conversational speech for น้องสคูป 🍨."""
    intent = nlp_result.intent
    entities = nlp_result.entities
    mood = entities.mood

    # 1. Mood Sommelier responses
    if mood == "อกหัก / ปลอบใจ":
        return "🥺 กอดๆ นะครับคนเก่ง! เรื่องแย่ๆ ให้มันผ่านไป ให้ไอติมหวานๆ เยียวยาหัวใจนะ น้องสคูปคัดเมนูช็อกโกแลตฟัดจ์เยียวยาใจมาให้ฟินๆ กอดแน่นๆ นะครับ 🍫💖"
    if mood == "คลายร้อน / สดชื่น":
        return "☀️ อากาศร้อนตับแตกแบบนี้ ต้องดับร้อนด้วยไอติมผลไม้และบิงซูเย็นฉ่ำ สดชื่นถึงใจแน่นอนครับบ! 🥭🍧"
    if mood == "ง่วงนอน / บูสต์พลัง":
        return "☕ ตื่นๆ ครับบ่ายนี้! น้องสคูปจัดไอติมกาแฟและดาร์กช็อกเข้มข้นมาบูสต์พลังให้ตาสว่างพร้อมลุยต่อเล้ยย ⚡"
    if mood == "ฉลอง / ปาร์ตี้":
        return "🎉 เย่ๆ ยินดีด้วยครับบ! ช่วงเวลาแห่งความสุขแบบนี้ ต้องฉลองด้วยเค้กไอติมและซันเดย์ถ้วยใหญ่สุดอลังการ จัดไปเล้ยย! 🎂🥳"

    # 2. Low Calorie / Health
    if intent == "calorie_inquiry" or entities.is_low_calorie:
        return "🏃‍♂️ สำหรับสายรักสุขภาพแต่ใจรักของหวาน! น้องสคูปคัดเมนูแคลอรี่ต่ำ สดชื่น ฟินได้สบายใจไม่ต้องรู้สึกผิดมาให้แล้วครับ! เลื่อนดูพร้อมวิธีเบิร์นได้เลยจ้า 👇💖"

    # 3. Specific Price Filter
    if intent == "price_filter" and entities.max_price:
        return f"💸 งบไม่เกิน {int(entities.max_price)} บาทก็ฟินได้! น้องสคูปคัด 5 เมนูสุดคุ้มในงบของคุณมาให้เรียบร้อยครับ ลองเลือกดูเลยน้าา 👇✨"

    # 4. Promotions
    if intent == "promotion":
        return "🏷️ รวมโปรโมชั่นเด็ดและเซ็ตสุดคุ้มประจำสัปดาห์! ซื้อ 1 แถม 1 และดีลพิเศษรออยู่ สั่งเลยครับบ 👇🔥"

    # 5. Random Top-5
    if intent == "random_top5":
        return "🎲 เลือกไม่ถูกใช่ไหมครับบ! ให้น้องสคูปจัดให้เลย สุ่ม 5 เมนูตัวท็อปยอดฮิตของ Swensen's มาให้แล้วครับบ ลองดูว่าถูกใจอันไหนน้า 👇🍨"

    # 6. Specific Flavor or Category
    if entities.flavor or entities.category:
        target = f"รส{entities.flavor}" if entities.flavor else f"หมวดหมู่{entities.category}"
        return f"🍨 ได้เลยครับ! น้องสคูปจัด 5 เมนู {target} แสนอร่อยมาให้ตามคำขอแล้วครับ เลื่อนดูการ์ดแล้วกดสั่งได้เลยน้าา 👇✨"

    # Default friendly greeting
    return f"🍦 น้องสคูปจัดเมนูแนะนำ ({top5_result.applied_filter_desc}) มาให้ 5 อันดับฟินๆ เลยครับ เลื่อนดูได้เลยน้าา 👇✨"

class LineWebhookHandler:
    def __init__(self, channel_secret: str = LINE_CHANNEL_SECRET, channel_access_token: str = LINE_CHANNEL_ACCESS_TOKEN):
        self.channel_secret = channel_secret
        self.channel_access_token = channel_access_token
        self.classifier = classifier
        self.recommender = recommender
        self.gachapon = gachapon_engine

    def send_line_reply(self, reply_token: str, messages: Union[List[Dict[str, Any]], Dict[str, Any]]) -> bool:
        """Send reply messages (Text + Flex Carousel) to LINE Messaging API using replyToken."""
        token = os.getenv("LINE_CHANNEL_ACCESS_TOKEN", self.channel_access_token)
        if not reply_token or not token or token.startswith("mock_"):
            logger.info("Mock or missing LINE_CHANNEL_ACCESS_TOKEN; skipping live LINE reply.")
            return False

        url = "https://api.line.me/v2/bot/message/reply"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}"
        }
        msg_list = messages if isinstance(messages, list) else [messages]
        payload = {
            "replyToken": reply_token,
            "messages": msg_list
        }
        try:
            res = requests.post(url, headers=headers, json=payload, timeout=5)
            if res.status_code == 200:
                logger.info(f"Successfully sent {len(msg_list)} reply message(s) to LINE for replyToken: {reply_token[:10]}...")
                return True
            else:
                logger.error(f"Failed to send LINE reply: {res.status_code} - {res.text}")
                print(f"❌ LINE API Reply Error ({res.status_code}): {res.text}")
                return False
        except Exception as e:
            logger.error(f"Error calling LINE reply API: {e}")
            print(f"❌ LINE API Exception: {e}")
            return False

    def handle_text_message(self, user_text: str, user_id: str = "guest_user") -> List[Dict[str, Any]]:
        """Process incoming user text and return both conversational text and interactive Flex Carousel."""
        clean_text = user_text.strip()
        logger.info(f"Processing message from [{user_id}]: '{clean_text}'")

        # 1. NLP Intent & Entity Classification
        nlp_result = self.classifier.classify(clean_text)
        logger.info(f"NLP Result: Intent={nlp_result.intent}, Confidence={nlp_result.confidence:.2f}, Entities={nlp_result.entities.model_dump()}")

        # 2. Check Welcome / Help Intent
        if nlp_result.intent == "help_welcome":
            welcome_text = {
                "type": "text",
                "text": "👋 สวัสดีครับ! ผมคือ 'น้องสคูป 🍨' ผู้ช่วย AI อัจฉริยะที่จะช่วยคุณค้นหาและเลือกไอศกรีม Swensen's ที่ใช่ที่สุดในทุกอารมณ์ครับ!"
            }
            welcome_msg = get_welcome_flex_message()
            welcome_msg["quickReply"] = get_default_quick_replies()
            return [welcome_text, welcome_msg]

        # 3. Check Gachapon Fortune Intent
        if nlp_result.intent == "gachapon_fortune":
            gacha_text = {
                "type": "text",
                "text": "🎰 หมุนตู้กาชาปองเรียบร้อย! กิ๊งๆๆ... ดวงไอติมนำโชคของคุณวันนี้ออกมาแล้วครับ ลุ้นกันเลยย! ✨"
            }
            gacha_data = self.gachapon.roll_gachapon()
            gacha_msg = build_gachapon_flex(gacha_data)
            gacha_msg["quickReply"] = get_default_quick_replies()
            return [gacha_text, gacha_msg]

        # 4. Recommender Engine Top 5 Selection
        top5_result = self.recommender.recommend(nlp_result, session_id=user_id)

        # 5. Build Conversational Text Bubble
        chat_text = generate_conversational_text(nlp_result, top5_result)
        text_message = {
            "type": "text",
            "text": chat_text
        }

        # 6. Generate LINE Flex Message Carousel
        flex_message = build_top5_carousel_flex(top5_result, query_text=clean_text)
        flex_message["quickReply"] = get_default_quick_replies()

        return [text_message, flex_message]

    def handle_postback(self, postback_data: str, user_id: str = "guest_user") -> List[Dict[str, Any]]:
        """Handle Postback Actions (e.g. '🔄 สุ่มใหม่ Top 5' reroll, '🎰 Gachapon')."""
        logger.info(f"Processing postback from [{user_id}]: '{postback_data}'")
        params = dict(urllib.parse.parse_qsl(postback_data))

        action = params.get("action", "")
        query = params.get("query", "สุ่มไอติมเด็ด Top 5")

        if action == "reroll":
            return self.handle_text_message(query if query else "สุ่มไอติมเด็ด Top 5", user_id=user_id)

        if action == "find_similar":
            prod_id_str = params.get("product_id", "")
            prod_name = params.get("name", "เมนูที่เลือก")
            try:
                prod_id = int(prod_id_str)
            except ValueError:
                prod_id = 1

            similar_result = self.recommender.find_similar(prod_id, top_k=5, session_id=user_id)
            similar_text = {
                "type": "text",
                "text": f"🔍 น้องสคูปคัด 5 เมนูที่มีรสชาติและสไตล์ใกล้เคียงกับ '{prod_name}' มาให้แล้วครับบ ลองเลือกดูอันที่ถูกใจได้เลยน้าา 👇✨"
            }
            similar_msg = build_top5_carousel_flex(similar_result, query_text=f"คล้ายกับ {prod_name}")
            similar_msg["quickReply"] = get_default_quick_replies()
            return [similar_text, similar_msg]

        if action == "gachapon":
            gacha_text = {
                "type": "text",
                "text": "🎰 หมุนตู้กาชาปองใหม่อีกรอบ! มาลุ้นดวงไอติมรอบใหม่กันเล้ยย! ✨"
            }
            gacha_data = self.gachapon.roll_gachapon()
            gacha_msg = build_gachapon_flex(gacha_data)
            gacha_msg["quickReply"] = get_default_quick_replies()
            return [gacha_text, gacha_msg]

        # Fallback
        return self.handle_text_message("สุ่มไอติม", user_id=user_id)

# Global Webhook Handler
webhook_handler = LineWebhookHandler()
