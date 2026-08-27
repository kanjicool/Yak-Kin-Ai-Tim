import os
from pathlib import Path
from pydantic import BaseModel
from dotenv import load_dotenv

# Load .env if present
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "swensens.db"
CATALOG_JSON_PATH = DATA_DIR / "swensens_catalog.json"
EMBEDDINGS_CACHE_PATH = DATA_DIR / "product_embeddings.pt"

# Swensen's Official Endpoints
SWENSENS_BASE_URL = "https://www.swensens1112.com/th"
SWENSENS_MENU_API = "https://api.swensens1112.com/menu?storeUid=1661"
SWENSENS_FLASHDEAL_API = "https://api.swensens1112.com/menu/flashdeal?storeUid=1661"

# App Base URL (supports dynamic Cloudflare Tunnel detection)
APP_BASE_URL = os.getenv("APP_BASE_URL", "http://localhost:5000")

# LINE Messaging API Credentials
LINE_CHANNEL_SECRET = os.getenv("LINE_CHANNEL_SECRET", "mock_line_channel_secret_swensens")
LINE_CHANNEL_ACCESS_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN", "mock_line_channel_access_token_swensens")

# NLP & BERT Settings
BERT_MODEL_NAME = os.getenv("BERT_MODEL_NAME", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
INTENT_CONFIDENCE_THRESHOLD = 0.65
MAX_CAROUSEL_ITEMS = 5

# Anti-Repeat Randomizer Settings
REPEAT_PENALTY_WEIGHT = 0.15
SESSION_MEMORY_SIZE = 10
