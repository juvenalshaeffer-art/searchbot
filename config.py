import os
from dotenv import load_dotenv
from settings import BASE_DIR, LOGS_DIR, DOWNLOADS_DIR
import logging

load_dotenv(BASE_DIR / ".env")

class Config:
    # Telegram
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    ADMIN_IDS = [int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]
    
    # Qdrant
    QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
    QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
    COLLECTION_NAME = os.getenv("QDRANT_COLLECTION_NAME", "documents_catalog")
    
    # System
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "50"))
    
    # Paths
    LOGS_DIR = LOGS_DIR
    DOWNLOADS_DIR = DOWNLOADS_DIR
    
    @classmethod
    def validate(cls):
        """Проверка критических настроек при старте"""
        if not cls.BOT_TOKEN:
            raise ValueError("❌ BOT_TOKEN не найден в .env")
        if not cls.ADMIN_IDS:
            raise ValueError("❌ ADMIN_IDS не найден в .env")
        os.makedirs(cls.LOGS_DIR, exist_ok=True)
        os.makedirs(cls.DOWNLOADS_DIR, exist_ok=True)

config = Config
config.validate()
