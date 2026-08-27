import pytest
from recommender.randomizer import FairRandomizer
from data.database import db

def test_top5_exact_count():
    """Verify that randomizer returns exactly 5 items when pool >= 5."""
    randomizer = FairRandomizer()
    products = db.get_all_products()
    assert len(products) >= 5

    selected = randomizer.select_top5(products, session_id="test_user_1")
    assert len(selected) == 5, f"Expected 5 items, got {len(selected)}"
    
    # Check all 5 are unique
    unique_ids = {p.id for p in selected}
    assert len(unique_ids) == 5, "All 5 selected items must be unique."

def test_anti_repeat_history_decay():
    """Verify that consecutive rerolls do not return the exact same 5 items."""
    randomizer = FairRandomizer()
    products = db.get_all_products()
    session_id = "test_user_reroll"

    # Roll 1
    roll_1 = randomizer.select_top5(products, session_id=session_id)
    ids_1 = {p.id for p in roll_1}

    # Roll 2 (immediately after)
    roll_2 = randomizer.select_top5(products, session_id=session_id)
    ids_2 = {p.id for p in roll_2}

    # The overlap between roll 1 and roll 2 should be very small (< 3 items)
    overlap = ids_1.intersection(ids_2)
    print(f"Overlap between 2 consecutive rolls: {len(overlap)} items ({overlap})")
    assert len(overlap) <= 2, f"Anti-repeat decay failed: too many repeated items ({len(overlap)})"

def test_fairness_distribution():
    """Test that items across multiple categories get picked fairly over 100 trials."""
    randomizer = FairRandomizer()
    products = db.get_all_products()
    session_id = "test_distribution"

    selection_counts = {}
    for _ in range(50):
        selected = randomizer.select_top5(products, session_id=session_id)
        for p in selected:
            selection_counts[p.id] = selection_counts.get(p.id, 0) + 1

    # Over 50 rolls (250 items total), at least 20 different products should have been picked
    distinct_products_picked = len(selection_counts)
    print(f"Distinct products picked across 50 rolls: {distinct_products_picked}/{len(products)}")
    assert distinct_products_picked >= 20, f"Randomization should be diverse (picked {distinct_products_picked})"

def test_find_similar_items():
    """Verify that recommender.find_similar returns 5 relevant products excluding the target."""
    from recommender.recommender import recommender
    products = db.get_all_products()
    assert len(products) > 5
    target = products[0]

    res = recommender.find_similar(target.id, top_k=5, session_id="test_sim")
    assert len(res.products) == 5
    # The target product itself must not be in the results
    result_ids = {p.id for p in res.products}
    assert target.id not in result_ids
    assert "ใกล้เคียงกับ" in res.applied_filter_desc
