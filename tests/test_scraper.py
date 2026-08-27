import json
import pytest
from data.database import db
from config.settings import CATALOG_JSON_PATH

def test_database_has_products():
    """Verify that SQLite database is populated with scraped products."""
    products = db.get_all_products()
    assert len(products) > 0, "Database should contain scraped products."

def test_product_attributes_integrity():
    """Verify that all products have complete, clean, and valid attributes."""
    products = db.get_all_products()
    for p in products:
        assert p.id > 0, f"Product ID must be positive: {p}"
        assert len(p.name_th) > 0, f"Product name_th cannot be empty: {p.id}"
        assert p.price > 0, f"Product price must be positive: {p.name_th} ({p.price})"
        assert p.image_url.startswith("http"), f"Image URL must be valid HTTP/HTTPS: {p.image_url}"
        assert len(p.category_th) > 0, f"Category Thai must not be empty: {p.id}"
        assert isinstance(p.flavors, list), f"Flavors must be a list: {p.id}"
        assert isinstance(p.taste_tags, list), f"Taste tags must be a list: {p.id}"

def test_product_real_cdn_images():
    """Verify that product images come from real Swensen's / Minor CDN domains."""
    products = db.get_all_products()
    valid_domains = ["cdn.swensens1112.com", "cdn.1112delivery.com", "firebasestorage.googleapis.com"]
    
    cdn_matched = sum(1 for p in products if any(d in p.image_url for d in valid_domains))
    assert cdn_matched >= len(products) * 0.95, f"At least 95% of products must have real CDN images (Found {cdn_matched}/{len(products)})."

def test_catalog_json_snapshot_exists():
    """Verify that catalog JSON backup exists and matches DB count."""
    assert CATALOG_JSON_PATH.exists(), "Catalog JSON snapshot must exist."
    with open(CATALOG_JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert len(data) == len(db.get_all_products())
