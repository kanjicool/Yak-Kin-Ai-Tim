import sqlite3
import json
from typing import List, Optional, Dict, Any
from pathlib import Path
from config.settings import DB_PATH
from data.models import Product

class Database:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = str(db_path)
        self.init_db()

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        """Initialize database schema with indexes for high performance."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY,
                    pos_id INTEGER,
                    name_th TEXT NOT NULL,
                    name_en TEXT NOT NULL,
                    category_th TEXT NOT NULL,
                    category_en TEXT NOT NULL,
                    price REAL NOT NULL,
                    description TEXT,
                    image_url TEXT NOT NULL,
                    is_available INTEGER DEFAULT 1,
                    flavors TEXT,
                    taste_tags TEXT,
                    popularity_score REAL DEFAULT 1.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_price ON products(price);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_category_th ON products(category_th);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_category_en ON products(category_en);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_is_available ON products(is_available);")
            conn.commit()

    def upsert_products(self, products: List[Product]) -> int:
        """Insert or replace products in the database."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            for p in products:
                cursor.execute("""
                    INSERT OR REPLACE INTO products (
                        id, pos_id, name_th, name_en, category_th, category_en,
                        price, description, image_url, is_available, flavors, taste_tags, popularity_score, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                """, (
                    p.id,
                    p.pos_id,
                    p.name_th,
                    p.name_en,
                    p.category_th,
                    p.category_en,
                    p.price,
                    p.description,
                    p.image_url,
                    1 if p.is_available else 0,
                    json.dumps(p.flavors, ensure_ascii=False),
                    json.dumps(p.taste_tags, ensure_ascii=False),
                    p.popularity_score
                ))
            conn.commit()
        return len(products)

    def get_all_products(self, only_available: bool = True) -> List[Product]:
        """Fetch all products."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = "SELECT * FROM products"
            if only_available:
                query += " WHERE is_available = 1"
            cursor.execute(query)
            rows = cursor.fetchall()
            return [self._row_to_product(r) for r in rows]

    def filter_products(
        self,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        category: Optional[str] = None,
        flavor: Optional[str] = None,
        taste: Optional[str] = None
    ) -> List[Product]:
        """Filter products by multiple structured criteria."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            conditions = ["is_available = 1"]
            params = []

            if min_price is not None:
                conditions.append("price >= ?")
                params.append(min_price)
            if max_price is not None:
                conditions.append("price <= ?")
                params.append(max_price)
            if category:
                conditions.append("(category_th LIKE ? OR category_en LIKE ?)")
                params.extend([f"%{category}%", f"%{category}%"])
            if flavor:
                conditions.append("(name_th LIKE ? OR name_en LIKE ? OR description LIKE ? OR flavors LIKE ?)")
                params.extend([f"%{flavor}%", f"%{flavor}%", f"%{flavor}%", f"%{flavor}%"])
            if taste:
                conditions.append("(description LIKE ? OR taste_tags LIKE ?)")
                params.extend([f"%{taste}%", f"%{taste}%"])

            sql = f"SELECT * FROM products WHERE {' AND '.join(conditions)} ORDER BY price ASC"
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            return [self._row_to_product(r) for r in rows]

    def _row_to_product(self, row: sqlite3.Row) -> Product:
        flavors = json.loads(row["flavors"]) if row["flavors"] else []
        taste_tags = json.loads(row["taste_tags"]) if row["taste_tags"] else []
        return Product(
            id=row["id"],
            pos_id=row["pos_id"],
            name_th=row["name_th"],
            name_en=row["name_en"],
            category_th=row["category_th"],
            category_en=row["category_en"],
            price=row["price"],
            description=row["description"] or "",
            image_url=row["image_url"],
            is_available=bool(row["is_available"]),
            flavors=flavors,
            taste_tags=taste_tags,
            popularity_score=row["popularity_score"]
        )

# Global DB instance
db = Database()
