# utils/config.py
import os
from dotenv import load_dotenv

load_dotenv()
PERPLEXITY_API_KEY = os.getenv("PERPLEXITY_API_KEY")

# --- NEW ---
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_FREE_API_KEY_HERE")
# --- END NEW ---

POSTGRES_CONFIG = {
    "dbname": "JARVIS",
    "user": "karthimurugesan",
    "password": "",
    "host": "localhost",
    "port": 5432
}

STM_CONDENSE_THRESHOLD = 5