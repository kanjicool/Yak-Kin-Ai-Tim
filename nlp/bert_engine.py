import logging
from typing import List, Tuple, Dict, Any, Optional
import torch
import numpy as np
from sentence_transformers import SentenceTransformer
from config.settings import BERT_MODEL_NAME, EMBEDDINGS_CACHE_PATH
from data.models import Product
from data.database import db

logger = logging.getLogger(__name__)

class BERTEngine:
    def __init__(self, model_name: str = BERT_MODEL_NAME):
        self.model_name = model_name
        logger.info(f"Loading BERT model: {self.model_name}...")
        self.model = SentenceTransformer(self.model_name)
        self.product_embeddings: Optional[torch.Tensor] = None
        self.product_ids: List[int] = []
        self.products: List[Product] = []

    def build_or_load_index(self, products: Optional[List[Product]] = None, force_rebuild: bool = False):
        """Build product embedding vectors or load from cache for sub-millisecond query matching."""
        if products is None:
            products = db.get_all_products()

        self.products = products
        self.product_ids = [p.id for p in products]

        if not products:
            logger.warning("No products available to index.")
            return

        if EMBEDDINGS_CACHE_PATH.exists() and not force_rebuild:
            try:
                logger.info(f"Loading cached embeddings from {EMBEDDINGS_CACHE_PATH}...")
                cached = torch.load(EMBEDDINGS_CACHE_PATH, map_location="cpu", weights_only=True)
                if cached.get("product_ids") == self.product_ids and cached.get("embeddings") is not None:
                    self.product_embeddings = cached["embeddings"]
                    logger.info(f"Successfully loaded {len(self.product_ids)} product embeddings from cache.")
                    return
            except Exception as e:
                logger.warning(f"Could not load cache: {e}. Rebuilding index...")

        # Construct rich descriptive text for semantic embedding
        texts_to_embed = []
        for p in products:
            flavors_str = ", ".join(p.flavors) if p.flavors else ""
            tastes_str = ", ".join(p.taste_tags) if p.taste_tags else ""
            text = f"{p.name_th} | {p.name_en} | หมวดหมู่: {p.category_th} {p.category_en} | ราคา {p.price} บาท | รสชาติ: {flavors_str} | สไตล์: {tastes_str} | รายละเอียด: {p.description}"
            texts_to_embed.append(text)

        logger.info(f"Encoding {len(texts_to_embed)} products with BERT...")
        embeddings = self.model.encode(texts_to_embed, convert_to_tensor=True, normalize_embeddings=True)
        self.product_embeddings = embeddings

        # Save to disk
        try:
            torch.save({"product_ids": self.product_ids, "embeddings": embeddings}, EMBEDDINGS_CACHE_PATH)
            logger.info(f"Saved product embeddings cache to {EMBEDDINGS_CACHE_PATH}")
        except Exception as e:
            logger.warning(f"Failed to save embeddings cache: {e}")

    def semantic_search(self, query: str, top_k: int = 20) -> List[Tuple[Product, float]]:
        """Calculate cosine similarity between query vector and all product vectors."""
        if self.product_embeddings is None or not self.products:
            self.build_or_load_index()

        if self.product_embeddings is None or len(self.products) == 0:
            return []

        # Encode query
        query_embedding = self.model.encode(query, convert_to_tensor=True, normalize_embeddings=True)

        # Cosine similarity: since vectors are normalized, dot product = cosine similarity
        similarities = torch.matmul(self.product_embeddings, query_embedding).cpu().numpy()

        results = []
        for idx, score in enumerate(similarities):
            results.append((self.products[idx], float(score)))

        # Sort descending by similarity
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]

# Global BERT Engine instance
bert_engine = BERTEngine()
