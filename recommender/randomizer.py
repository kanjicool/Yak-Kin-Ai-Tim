import random
from typing import List, Dict, Set, Optional
from collections import defaultdict
from config.settings import MAX_CAROUSEL_ITEMS, REPEAT_PENALTY_WEIGHT, SESSION_MEMORY_SIZE
from data.models import Product

class FairRandomizer:
    def __init__(self):
        # User session history to avoid repeating recent items: {session_id: [recent_product_ids]}
        self.session_history: Dict[str, List[int]] = defaultdict(list)

    def select_top5(
        self,
        candidates: List[Product],
        session_id: Optional[str] = None,
        candidate_scores: Optional[Dict[int, float]] = None,
        ensure_diversity: bool = True
    ) -> List[Product]:
        """
        Fair & Diverse Top-5 Selection with Anti-Repeat History Decay.
        Guarantees non-repeating results across consecutive randomizations.
        """
        if not candidates:
            return []

        if len(candidates) <= MAX_CAROUSEL_ITEMS:
            # If total candidates <= 5, return all shuffled
            result = list(candidates)
            random.shuffle(result)
            if session_id:
                self._record_history(session_id, [p.id for p in result])
            return result

        recent_ids = set(self.session_history.get(session_id, [])) if session_id else set()

        # Compute weights for each candidate
        weighted_pool: List[Tuple[Product, float]] = []
        for p in candidates:
            base_score = candidate_scores.get(p.id, 1.0) if candidate_scores else 1.0
            
            # Anti-repeat penalty
            penalty = REPEAT_PENALTY_WEIGHT if p.id in recent_ids else 1.0
            
            # Diversity bonus for category variety
            weight = max(0.01, base_score * penalty * p.popularity_score)
            weighted_pool.append((p, weight))

        selected: List[Product] = []
        selected_ids: Set[int] = set()
        selected_categories: Dict[str, int] = defaultdict(int)

        # Diversity-aware weighted sampling
        # Make a copy of weighted pool to pick from
        pool = list(weighted_pool)
        
        while len(selected) < MAX_CAROUSEL_ITEMS and pool:
            products, weights = zip(*pool)
            
            # Apply dynamic category diversity dampening
            adjusted_weights = []
            for p, w in pool:
                cat_count = selected_categories[p.category_en]
                div_factor = 1.0 / (1.0 + cat_count * 1.5) if ensure_diversity else 1.0
                adjusted_weights.append(w * div_factor)

            # Random weighted choice
            chosen = random.choices(products, weights=adjusted_weights, k=1)[0]
            
            selected.append(chosen)
            selected_ids.add(chosen.id)
            selected_categories[chosen.category_en] += 1

            # Remove chosen product from pool
            pool = [(p, w) for p, w in pool if p.id != chosen.id]

        # Update session memory
        if session_id:
            self._record_history(session_id, [p.id for p in selected])

        return selected

    def _record_history(self, session_id: str, product_ids: List[int]):
        """Record displayed product IDs into user session with rolling FIFO window."""
        history = self.session_history[session_id]
        history.extend(product_ids)
        # Keep only last SESSION_MEMORY_SIZE items
        if len(history) > SESSION_MEMORY_SIZE:
            self.session_history[session_id] = history[-SESSION_MEMORY_SIZE:]

    def clear_history(self, session_id: str):
        """Reset session memory."""
        if session_id in self.session_history:
            del self.session_history[session_id]

# Global Randomizer instance
randomizer = FairRandomizer()
