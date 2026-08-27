import logging
from typing import List, Optional, Dict, Any
from data.models import Product, NLPResult, Top5Result
from data.database import db
from nlp.bert_engine import bert_engine
from recommender.randomizer import randomizer
from recommender.nutrition import nutrition_engine

logger = logging.getLogger(__name__)

class IceCreamRecommender:
    def __init__(self):
        self.db = db
        self.bert = bert_engine
        self.randomizer = randomizer
        self.nutrition = nutrition_engine

    def recommend(self, nlp_result: NLPResult, session_id: Optional[str] = None) -> Top5Result:
        """
        End-to-end recommendation pipeline with Typo-Tolerant Hybrid Scoring,
        Calorie & Mood Filtering, and Anti-Repeat Fair Randomization.
        """
        entities = nlp_result.entities
        all_products = self.db.get_all_products()

        if not all_products:
            logger.warning("No products in database.")
            return Top5Result(
                products=[],
                total_candidates=0,
                applied_filter_desc="ไม่มีรายการสินค้าในระบบ",
                session_id=session_id
            )

        # 1. Apply Constraint Filters from Extracted Entities
        filtered = list(all_products)
        filter_descriptions = []

        # Price Constraints
        if entities.max_price is not None:
            filtered = [p for p in filtered if p.price <= entities.max_price]
            filter_descriptions.append(f"ราคาไม่เกิน {int(entities.max_price)}฿")

        if entities.min_price is not None:
            filtered = [p for p in filtered if p.price >= entities.min_price]
            filter_descriptions.append(f"ราคาตั้งแต่ {int(entities.min_price)}฿")

        # Category Constraint
        if entities.category:
            cat_matched = [
                p for p in filtered
                if entities.category.lower() in p.category_en.lower() or entities.category in p.category_th
            ]
            if cat_matched:
                filtered = cat_matched
                filter_descriptions.append(f"หมวดหมู่ {entities.category}")

        # Flavor Constraint
        if entities.flavor:
            flavor_matched = [
                p for p in filtered
                if entities.flavor in p.flavors or entities.flavor in p.name_th or entities.flavor in p.description
            ]
            if flavor_matched:
                filtered = flavor_matched
                filter_descriptions.append(f"รส {entities.flavor}")

        # Taste / Texture Constraint
        if entities.taste:
            taste_matched = [
                p for p in filtered
                if entities.taste in p.taste_tags or entities.taste in p.description
            ]
            if taste_matched:
                filtered = taste_matched
                filter_descriptions.append(f"สไตล์ {entities.taste}")

        # Low Calorie / Health Constraint
        if entities.is_low_calorie or nlp_result.intent == "calorie_inquiry":
            low_cal_matched = [
                p for p in filtered
                if self.nutrition.estimate_calories(p) <= 280 or p.category_en in ["Scoop", "Smoothie", "Beverage"]
            ]
            if low_cal_matched:
                filtered = low_cal_matched
            filter_descriptions.append("แคลอรี่ต่ำ สดชื่น ไม่อ้วน")

        # Mood & Occasion Constraint
        if entities.mood:
            filter_descriptions.append(f"สำหรับ {entities.mood}")

        # 2. Compute BERT Semantic Relevance Scores
        semantic_query = nlp_result.semantic_query or nlp_result.entities.raw_query
        bert_matches = self.bert.semantic_search(semantic_query, top_k=len(all_products))
        bert_score_map = {p.id: score for p, score in bert_matches}

        # If filtered candidates is < 5, fill remaining pool from top semantic matches without losing matched ones
        if len(filtered) < 5:
            matched_ids = {p.id for p in filtered}
            additional_candidates = [
                p for p, _ in bert_matches
                if p.id not in matched_ids and (entities.max_price is None or p.price <= entities.max_price)
            ]
            needed = 5 - len(filtered)
            filtered.extend(additional_candidates[:needed])

        candidate_scores: Dict[int, float] = {}
        for p in filtered:
            sim = bert_score_map.get(p.id, 0.5)
            # Boost if low calorie inquiry
            if entities.is_low_calorie:
                kcal = self.nutrition.estimate_calories(p)
                kcal_bonus = max(0.0, (400 - kcal) / 400.0)
                sim += 0.2 * kcal_bonus

            norm_sim = max(0.1, (sim + 1.0) / 2.0)
            candidate_scores[p.id] = norm_sim

        # 3. Select Fair & Diverse Top 5
        top5_products = self.randomizer.select_top5(
            candidates=filtered,
            session_id=session_id,
            candidate_scores=candidate_scores,
            ensure_diversity=True
        )

        filter_desc = " • ".join(filter_descriptions) if filter_descriptions else "สุ่มเมนูยอดนิยม & ไอติมแนะนำ"

        return Top5Result(
            products=top5_products,
            total_candidates=len(filtered),
            applied_filter_desc=filter_desc,
            is_randomized=True,
            session_id=session_id
        )

    def find_similar(self, product_id: int, top_k: int = 5, session_id: Optional[str] = None) -> Top5Result:
        """Find the Top 5 most semantically similar ice cream items to a given product."""
        all_products = self.db.get_all_products()
        target = next((p for p in all_products if p.id == product_id), None)
        
        if not target:
            # Fallback to general random
            return self.recommend(NLPResult(intent="random_top5", confidence=1.0, entities=QueryEntities(), semantic_query="ไอติมแนะนำ"), session_id=session_id)

        # Build semantic search context based on product attributes
        flavor_str = " ".join(target.flavors)
        taste_str = " ".join(target.taste_tags)
        query = f"{target.name_th} {target.category_th} {flavor_str} {taste_str} {target.description[:80]}"

        # Exclude the target product itself from candidates
        candidates = [p for p in all_products if p.id != target.id]
        bert_matches = self.bert.semantic_search(query, top_k=len(candidates))
        bert_score_map = {p.id: score for p, score in bert_matches}

        candidate_scores: Dict[int, float] = {}
        for p in candidates:
            sim = bert_score_map.get(p.id, 0.5)
            # Boost if same flavor or category
            if any(f in p.flavors for f in target.flavors if f):
                sim += 0.2
            if p.category_en == target.category_en:
                sim += 0.1
            candidate_scores[p.id] = max(0.1, (sim + 1.0) / 2.0)

        # Sort directly by similarity score for best relevance
        sorted_candidates = sorted(candidates, key=lambda p: candidate_scores.get(p.id, 0.0), reverse=True)
        top_similar = sorted_candidates[:top_k]

        return Top5Result(
            products=top_similar,
            total_candidates=len(candidates),
            applied_filter_desc=f"เมนูสไตล์ใกล้เคียงกับ '{target.name_th}'",
            is_randomized=False,
            session_id=session_id
        )

# Global Recommender instance
recommender = IceCreamRecommender()
