import json
import logging
from typing import List
from config.settings import CATALOG_JSON_PATH
from data.database import db
from data.models import Product
from scraper.swensens_scraper import SwensensScraper

logger = logging.getLogger(__name__)

class DataPipeline:
    def __init__(self):
        self.scraper = SwensensScraper()

    def run(self, force_refresh: bool = False) -> List[Product]:
        """Execute full data scraping, cleaning, JSON snapshot export, and SQLite storage."""
        logger.info("Starting Swensen's data pipeline execution...")
        try:
            raw_data = self.scraper.fetch_menu_data()
            products = self.scraper.parse_products(raw_data)
            
            if not products:
                raise ValueError("No products parsed from live scraper.")

            # Save snapshot to JSON
            catalog_dict = [p.model_dump() for p in products]
            with open(CATALOG_JSON_PATH, "w", encoding="utf-8") as f:
                json.dump(catalog_dict, f, ensure_ascii=False, indent=2)
            logger.info(f"Saved catalog snapshot to {CATALOG_JSON_PATH}")

            # Upsert into SQLite
            count = db.upsert_products(products)
            logger.info(f"Successfully upserted {count} products to SQLite database.")
            return products

        except Exception as e:
            logger.error(f"Scraping error: {e}. Attempting fallback to existing catalog JSON snapshot...")
            if CATALOG_JSON_PATH.exists():
                with open(CATALOG_JSON_PATH, "r", encoding="utf-8") as f:
                    cached_data = json.load(f)
                    products = [Product(**item) for item in cached_data]
                    db.upsert_products(products)
                    logger.info(f"Recovered {len(products)} products from snapshot.")
                    return products
            else:
                logger.error("No local catalog snapshot found. Pipeline failed.")
                raise e

# Pipeline Singleton
pipeline = DataPipeline()
