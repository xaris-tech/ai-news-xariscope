import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")

class Config:
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY", "")
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
    FB_PAGE_ID = os.getenv("FB_PAGE_ID", "")
    FB_PAGE_ACCESS_TOKEN = os.getenv("FB_PAGE_ACCESS_TOKEN", "")
    GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS", "")
    GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")
    NEWS_RSS_FEEDS = os.getenv("NEWS_RSS_FEEDS", "").split(",")

    OUTPUT_DIR = BASE_DIR / "output"
    LOG_FILE = BASE_DIR / "posts_log.csv"

    @classmethod
    def validate(cls):
        has_ai_key = bool(cls.GEMINI_API_KEY or cls.GROQ_API_KEY)
        if not has_ai_key:
            raise ValueError("Missing AI API key: either GEMINI_API_KEY or GROQ_API_KEY")
        
        required = [
            ("FB_PAGE_ID", cls.FB_PAGE_ID),
            ("FB_PAGE_ACCESS_TOKEN", cls.FB_PAGE_ACCESS_TOKEN),
        ]
        missing = [name for name, val in required if not val]
        if missing:
            raise ValueError(f"Missing required config: {', '.join(missing)}")
        return True

config = Config()