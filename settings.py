from pathlib import Path

# --- Пути ---
BASE_DIR = Path(__file__).resolve().parent
LOGS_DIR = BASE_DIR / "logs"
DOWNLOADS_DIR = BASE_DIR / "downloads"

# --- Обработка файлов ---
SUPPORTED_EXTENSIONS = {
    "pdf": "application/pdf",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "xls": "application/vnd.ms-excel",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "png": "image/png",
    "tiff": "image/tiff"
}

# --- Чанкинг текста ---
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

# --- Таймауты и ретраи ---
REQUEST_TIMEOUT = 30
MAX_RETRIES = 3
RETRY_DELAY = 2
