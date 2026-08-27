import json
import pytest
from data.database import db
from nlp.intent_classifier import classifier
from recommender.recommender import recommender
from recommender.gimmicks import gachapon_engine
from line_bot.flex_carousel import build_top5_carousel_flex, create_product_bubble, build_gachapon_flex

def test_flex_message_schema():
    """Verify that Flex Message Carousel conforms strictly to LINE Messaging API schema."""
    nlp_res = classifier.classify("อยากกินไอติมช็อกโกแลต ไม่เกิน 300 บาท")
    top5_res = recommender.recommend(nlp_res, session_id="test_flex")

    flex = build_top5_carousel_flex(top5_res, query_text="อยากกินไอติมช็อกโกแลต ไม่เกิน 300 บาท")

    # 1. Top level keys
    assert flex["type"] == "flex"
    assert "altText" in flex and len(flex["altText"]) > 0
    assert flex["contents"]["type"] == "carousel"
    
    bubbles = flex["contents"]["contents"]
    assert 1 <= len(bubbles) <= 10, "LINE Carousel supports between 1 and 10 bubbles"
    assert len(bubbles) == 5, f"Expected exactly 5 bubbles in Top 5 Carousel, got {len(bubbles)}"

    # 2. Bubble inspection
    for b in bubbles:
        assert b["type"] == "bubble"
        assert b["size"] == "kilo"
        
        # Hero Image
        hero = b["hero"]
        assert hero["type"] == "image"
        assert hero["url"].startswith("http")
        assert hero["aspectRatio"] in ["1:1", "4:3", "16:9", "20:13"]
        assert hero["aspectMode"] == "cover"

        # Body
        body = b["body"]
        assert body["type"] == "box"
        assert body["layout"] == "vertical"

        # Footer Actions
        footer = b["footer"]
        assert footer["type"] == "box"
        footer_items = footer["contents"]
        assert len(footer_items) >= 2
        # Check horizontal action row
        assert footer_items[0]["type"] == "box"
        assert len(footer_items[0]["contents"]) == 2
        assert "สั่งเลย" in footer_items[0]["contents"][0]["action"]["label"]
        assert "/checkout/" in footer_items[0]["contents"][0]["action"]["uri"]
        assert "เว็บไซต์" in footer_items[0]["contents"][1]["action"]["label"]
        assert "swensens1112.com" in footer_items[0]["contents"][1]["action"]["uri"]
        # Check Find Similar button
        assert footer_items[1]["type"] == "button"
        assert footer_items[1]["action"]["type"] == "postback"
        assert "action=find_similar" in footer_items[1]["action"]["data"]

def test_checkout_mockup_page():
    """Verify that the mock checkout web page renders successfully with status 200 and product info."""
    from api.server import app
    client = app.test_client()
    res = client.get("/checkout/1")
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert "SWENSEN'S 1112" in html
    assert "ที่อยู่จัดส่ง" in html
    assert "PromptPay" in html
    assert "initMap" in html

def test_gachapon_flex_schema():
    """Verify that Gachapon Fortune Flex message generates valid JSON."""
    gacha_data = gachapon_engine.roll_gachapon()
    gacha_flex = build_gachapon_flex(gacha_data)

    assert gacha_flex["type"] == "flex"
    assert "🎰" in gacha_flex["altText"]
    assert gacha_flex["contents"]["type"] == "bubble"
    assert gacha_flex["contents"]["header"]["backgroundColor"] == "#7C3AED"

def test_flex_json_serializability():
    """Ensure Flex Message is 100% JSON serializable with no missing fields or circular refs."""
    products = db.get_all_products()[:5]
    for p in products:
        bubble = create_product_bubble(p)
        json_str = json.dumps(bubble, ensure_ascii=False)
        assert len(json_str) > 100
