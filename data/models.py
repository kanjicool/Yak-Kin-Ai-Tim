from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class Product(BaseModel):
    id: int
    pos_id: Optional[int] = None
    name_th: str
    name_en: str
    category_th: str
    category_en: str
    price: float
    description: str
    image_url: str
    is_available: bool = True
    flavors: List[str] = Field(default_factory=list)
    taste_tags: List[str] = Field(default_factory=list)
    popularity_score: float = 1.0

class Category(BaseModel):
    id: int
    name_th: str
    name_en: str
    item_count: int = 0

class QueryEntities(BaseModel):
    category: Optional[str] = None
    flavor: Optional[str] = None
    taste: Optional[str] = None
    mood: Optional[str] = None
    is_low_calorie: bool = False
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    keywords: List[str] = Field(default_factory=list)
    raw_query: str = ""

class NLPResult(BaseModel):
    intent: str
    confidence: float
    entities: QueryEntities
    semantic_query: str

class Top5Result(BaseModel):
    products: List[Product]
    total_candidates: int
    applied_filter_desc: str
    is_randomized: bool = True
    session_id: Optional[str] = None
