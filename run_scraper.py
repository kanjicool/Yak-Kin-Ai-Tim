import sys
import logging
from pathlib import Path

# Ensure root directory is in sys.path
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from scraper.pipeline import pipeline
from nlp.bert_engine import bert_engine

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("run_scraper")

def main():
    print("=" * 65)
    print("🍦 [yak kin ai-tim] Starting Swensen's Web Scraper & Pipeline...")
    print("=" * 65)

    # 1. Run Scraper & Data Pipeline
    products = pipeline.run(force_refresh=True)
    print(f"\n✅ Scraped and cleaned {len(products)} products from Swensen's!")

    # 2. Build and Cache BERT Embeddings
    print("\n🧠 Pre-computing and caching BERT Semantic Embeddings...")
    bert_engine.build_or_load_index(products=products, force_rebuild=True)
    print("✅ BERT Embeddings computed and cached successfully!")

    # 3. Print Catalog Summary
    print("\n📊 Sample Scraped Catalog Items:")
    for i, p in enumerate(products[:5]):
        print(f"  [{i+1}] {p.name_th} | ฿{p.price} | {p.category_th} | {p.image_url}")

    print("\n🎉 Pipeline Execution Completed Successfully!")

if __name__ == "__main__":
    main()
