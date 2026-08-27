import time
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from nlp.intent_classifier import classifier
from recommender.recommender import recommender
from line_bot.flex_carousel import build_top5_carousel_flex

def run_latency_benchmark():
    test_queries = [
        "อยากกินไอติมเค้ก ไม่เกิน 500 บาท",
        "สุ่มไอติมมาให้ 5 อันดิ",
        "แนะนำไอติมเปรี้ยวๆ สดชื่นคลายร้อนหน่อย",
        "มีไอติมมะม่วงอกร่องทองไหม",
        "มีโปร 1 แถม 1 อะไรบ้างตอนนี้",
        "ขอไอติมช็อกโกแลตเข้มข้น งบ 200",
        "ไอติมราคาประหยัด",
        "สุ่มใหม่อีกรอบดิ",
        "อยากกินอะไรหวานมันเนียนนุ่ม",
        "เค้กวันเกิดราคาเท่าไหร่"
    ]

    print("=" * 65)
    print("⚡ [Benchmark] Measuring End-to-End NLP & Recommendation Latency")
    print("=" * 65)

    times = []
    # Warmup
    for q in test_queries[:2]:
        res = classifier.classify(q)
        recommender.recommend(res, session_id="warmup")

    # Benchmark loop
    for i, q in enumerate(test_queries):
        start = time.perf_counter()
        
        # 1. NLP
        nlp_res = classifier.classify(q)
        # 2. Recommendation
        top5_res = recommender.recommend(nlp_res, session_id=f"user_{i}")
        # 3. Flex Generation
        flex = build_top5_carousel_flex(top5_res, query_text=q)
        
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        times.append(elapsed_ms)
        print(f"[{i+1:02d}] Query: '{q}' -> Latency: {elapsed_ms:.2f} ms | Found {len(top5_res.products)} items")

    avg_ms = sum(times) / len(times)
    min_ms = min(times)
    max_ms = max(times)

    print("-" * 65)
    print(f"📊 Results Summary (Target: < 1500 ms):")
    print(f"   • Average Latency : {avg_ms:.2f} ms  (🚀 Fast!)")
    print(f"   • Min Latency     : {min_ms:.2f} ms")
    print(f"   • Max Latency     : {max_ms:.2f} ms")
    print("=" * 65)

    assert avg_ms < 1500.0, f"Average latency must be < 1500ms, got {avg_ms:.2f}ms"
    print("✅ Latency Checkpoint Passed with Flying Colors!")

if __name__ == "__main__":
    run_latency_benchmark()
