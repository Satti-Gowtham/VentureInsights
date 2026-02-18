import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "data/chroma_db")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    USER_AGENT = os.getenv("USER_AGENT", "VentureInsights/1.0")
    try:
        from hdbscan import HDBSCAN
        HAS_HDBSCAN = True
    except ImportError:
        HAS_HDBSCAN = False
        print("HDBSCAN not found, falling back to KMeans")

config = Config()
