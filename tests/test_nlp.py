import pytest
from nlp.intent_classifier import classifier
from nlp.entity_extractor import extractor
from nlp.bert_engine import bert_engine

TEST_CASES = [
    # 1. Price + Flavor / Category combinations
    ("อยากกินไอติมเค้ก ไม่เกิน 500 บาท", "price_filter", {"category": "Cake", "max_price": 500.0}),
    ("มีไอติมมะม่วงไม่เกิน 200 ไหม", "price_filter", {"flavor": "มะม่วง", "max_price": 200.0}),
    ("งบ 150 บาท กินอะไรได้บ้าง", "price_filter", {"max_price": 150.0}),
    ("ไอติมราคา 100-300 บาท", "price_filter", {"min_price": 100.0, "max_price": 300.0}),
    ("ขอไอติมราคาประหยัด", "price_filter", {"max_price": 200.0}),
    
    # 2. Random & Top-5 requests
    ("สุ่มไอติมมาให้ 5 อันดิ", "random_top5", {}),
    ("สุ่มไอติมเด็ดๆ 5 อย่าง", "random_top5", {}),
    ("กินอะไรดีเลือกไม่ถูก", "random_top5", {}),
    ("จัด top 5 มาให้หน่อย", "random_top5", {}),
    ("สุ่มเมนูยอดฮิต", "random_top5", {}),

    # 3. Typo-tolerant searches
    ("อยากกินเค้กช็อคโกแลต 400 บาท", "price_filter", {"category": "Cake", "flavor": "ช็อกโกแลต", "max_price": 400.0}),
    ("ขอไอติมรสสตอเบอรี่เปรี้ยวๆ", "search_icecream", {"flavor": "สตรอว์เบอร์รี"}),
    ("มีไอติมรสวนิลาไหม", "search_icecream", {"flavor": "วานิลลา"}),
    ("อยากกินบิงซุผลไม้", "search_icecream", {"category": "Bingsu"}),

    # 4. Calorie & Health Inquiries
    ("ขอไอติมแคลน้อย ไม่อ้วน คุมน้ำหนัก", "calorie_inquiry", {}),
    ("มีไอติมกี่แคลอรี่ แคลต่ำบ้าง", "calorie_inquiry", {}),

    # 5. Gachapon & Fortune
    ("หมุนตู้กาชาปองไอติม", "gachapon_fortune", {}),
    ("เสี่ยงเซียมซีดวงไอติมวันนี้", "gachapon_fortune", {}),

    # 6. Mood & Sommelier
    ("อกหัก กินอะไรปลอบใจดี", "mood_sommelier", {}),
    ("อากาศร้อนมาก อยากคลายร้อน", "mood_sommelier", {}),

    # 7. Taste & Textures
    ("แนะนำไอติมเปรี้ยวๆ สดชื่นคลายร้อนหน่อย", "recommend_by_taste", {"taste": "เปรี้ยวสดชื่น"}),
    ("อยากกินอะไรหวานมันเนียนนุ่ม", "recommend_by_taste", {"taste": "หวานละมุน"}),
    ("ขอไอติมรสเข้มข้นสะใจ", "recommend_by_taste", {"taste": "เข้มข้น"}),

    # 8. Specific Flavors & Categories
    ("มีไอติมรสช็อกโกแลตอะไรบ้าง", "search_icecream", {"flavor": "ช็อกโกแลต"}),
    ("อยากกินไอศกรีมทุเรียนหมอนทอง", "search_icecream", {"flavor": "ทุเรียน"}),
    ("มีมินิควอทอะไรบ้าง", "search_icecream", {"category": "Quart"}),
    ("อยากสั่งสมูทตี้ปั่น", "search_icecream", {"category": "Smoothie"}),
    ("มีไอติมรสชาเขียวมัทฉะไหม", "search_icecream", {"flavor": "ชาเขียว"}),

    # 9. Promotions
    ("มีโปรโมชั่น 1 แถม 1 อะไรบ้าง", "promotion", {}),
    ("ตอนนี้มีโปรลดราคาอะไรเด็ดๆ ไหม", "promotion", {}),
    ("เซ็ตสุดคุ้มมีอะไรบ้าง", "promotion", {}),

    # 10. Help & Welcome
    ("สวัสดีครับ", "help_welcome", {}),
    ("ทำอะไรได้บ้าง ช่วยด้วย", "help_welcome", {})
]

def test_intent_accuracy_benchmark():
    """Benchmark Intent Classification across 30+ diverse queries (Target: >85%)."""
    correct = 0
    total = len(TEST_CASES)

    for query, expected_intent, _ in TEST_CASES:
        result = classifier.classify(query)
        if result.intent == expected_intent:
            correct += 1
        else:
            print(f"Mismatch for '{query}': Got '{result.intent}', Expected '{expected_intent}'")

    accuracy = (correct / total) * 100.0
    print(f"\nNLP Intent Benchmark Accuracy: {accuracy:.2f}% ({correct}/{total})")
    assert accuracy >= 90.0, f"NLP Intent accuracy must be >= 90%, got {accuracy:.2f}%"

def test_typo_normalization_and_entity_extraction():
    """Test price, category, flavor typos, calories, and mood extraction."""
    # Test 1: Typo "ช็อค" -> "ช็อกโกแลต"
    e1 = extractor.extract("อยากกินเค้กช็อคโกแลต ไม่เกิน 450")
    assert e1.flavor == "ช็อกโกแลต"
    assert e1.category == "Cake"
    assert e1.max_price == 450.0

    # Test 2: Typo "สตอเบอรี่" -> "สตรอว์เบอร์รี"
    e2 = extractor.extract("ขอไอติมสตอเบอรี่")
    assert e2.flavor == "สตรอว์เบอร์รี"

    # Test 3: Typo "วนิลา" -> "วานิลลา"
    e3 = extractor.extract("วนิลา 1 ลูก")
    assert e3.flavor == "วานิลลา"

    # Test 4: Low calorie extraction
    e4 = extractor.extract("ขอไอติมแคลน้อย ไม่อ้วน")
    assert e4.is_low_calorie is True

    # Test 5: Mood extraction
    e5 = extractor.extract("อกหัก อยากกินไอติม")
    assert e5.mood == "อกหัก / ปลอบใจ"

def test_bert_semantic_search():
    """Test BERT semantic search returns relevant products with high cosine similarity."""
    results = bert_engine.semantic_search("ช็อกโกแลตฟัดจ์เข้มข้น", top_k=5)
    assert len(results) == 5
    top_product, top_score = results[0]
    assert top_score > 0.3, f"Top semantic score should be significant: {top_score}"
    assert any("ช็อก" in top_product.name_th or "choc" in top_product.name_en.lower() or "ช็อกโกแลต" in top_product.flavors for top_product, _ in results[:3])
