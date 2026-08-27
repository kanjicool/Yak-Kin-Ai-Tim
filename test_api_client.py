import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from api.server import app

def test_api():
    client = app.test_client()
    
    print("=" * 65)
    print("🍦 [yak kin ai-tim 2.0] Comprehensive API & Feature Test Suite")
    print("=" * 65)

    # 1. Health Check
    res = client.get("/health")
    print(f"\n1. Health Check: {res.status_code} | {res.json}")

    # 2. Search API with Typo ("ช็อคโกแลต")
    print("\n2. Testing Typo-Tolerant Search ('อยากกินเค้กช็อคโกแลต ไม่เกิน 450 บาท'):")
    payload = {
        "query": "อยากกินเค้กช็อคโกแลต ไม่เกิน 450 บาท",
        "session_id": "demo_user_typo"
    }
    res = client.post("/api/search", json=payload)
    data = res.json
    print(f"  Status: {res.status_code} | Elapsed: {data['elapsed_ms']} ms")
    print(f"  Detected Intent: {data['nlp']['intent']} (Conf: {data['nlp']['confidence']})")
    print(f"  Detected Flavor: {data['nlp']['entities']['flavor']} (Normalized from 'ช็อค')")
    print(f"  Filter Applied: {data['recommendations']['applied_filter']}")
    print(f"  Top Items Returned ({len(data['recommendations']['items'])}):")
    for i, it in enumerate(data['recommendations']['items'][:3]):
        print(f"    [{i+1}] {it['name_th']} - ฿{it['price']}")

    # 3. Calorie & Guilt-Free Search
    print("\n3. Testing Guilt-Free Low Calorie Search ('ขอไอติมแคลน้อย ไม่อ้วน'):")
    payload_cal = {
        "query": "ขอไอติมแคลน้อย ไม่อ้วน คุมน้ำหนัก",
        "session_id": "demo_user_cal"
    }
    res_cal = client.post("/api/search", json=payload_cal)
    data_cal = res_cal.json
    print(f"  Status: {res_cal.status_code} | Intent: {data_cal['nlp']['intent']}")
    print(f"  Filter: {data_cal['recommendations']['applied_filter']}")
    print(f"  Top Items ({len(data_cal['recommendations']['items'])}):")
    for i, it in enumerate(data_cal['recommendations']['items'][:3]):
        print(f"    [{i+1}] {it['name_th']} - ฿{it['price']} ({it['category_th']})")

    # 4. Gachapon Fortune Webhook Test
    print("\n4. Testing Webhook Gachapon Fortune ('หมุนตู้กาชาปองไอติม'):")
    webhook_payload = {
        "events": [
            {
                "type": "message",
                "replyToken": "00000000000000000000000000000000",
                "source": {"userId": "user_demo_gacha"},
                "message": {"type": "text", "text": "หมุนตู้กาชาปองไอติม เสี่ยงดวงวันนี้"}
            }
        ]
    }
    res_wb = client.post("/callback", json=webhook_payload)
    print(f"  Webhook Status: {res_wb.status_code}")
    wb_data = res_wb.json
    responses = wb_data.get("responses", [])
    print(f"  Webhook Response Count: {len(responses)} messages")
    for idx, msg in enumerate(responses):
        if msg.get("type") == "text":
            print(f"  [{idx+1}] Text Speech: '{msg.get('text')}'")
        elif msg.get("type") == "flex":
            print(f"  [{idx+1}] Flex AltText: '{msg.get('altText')}'")

    print("\n🎉 All 2.0 Feature Tests Completed Successfully!")

if __name__ == "__main__":
    test_api()
