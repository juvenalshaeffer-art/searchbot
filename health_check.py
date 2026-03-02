#!/usr/bin/env python3
"""
Проверка здоровья бота и зависимостей
Запускается каждые 5 минут через cron/launchd
"""

import os
import sys
import requests
import logging
from datetime import datetime
from pathlib import Path

# Настройки
BOT_PROCESS_NAME = "main.py"
QDRANT_URL = "http://localhost:6333"
LOG_FILE = Path(__file__).parent / "logs" / "health_check.log"
MAX_LOG_SIZE = 5 * 1024 * 1024  # 5 MB

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def check_qdrant() -> bool:
    """Проверка доступности Qdrant"""
    try:
        response = requests.get(QDRANT_URL, timeout=5)
        if response.status_code == 200:
            logger.info("✅ Qdrant доступен")
            return True
        else:
            logger.error(f"❌ Qdrant вернул статус {response.status_code}")
            return False
    except Exception as e:
        logger.error(f"❌ Qdrant недоступен: {e}")
        return False

def check_bot_process() -> bool:
    """Проверка запущенности процесса бота"""
    try:
        import subprocess
        result = subprocess.run(
            ["pgrep", "-f", BOT_PROCESS_NAME],
            capture_output=True,
            text=True
        )
        if result.returncode == 0 and result.stdout.strip():
            logger.info(f"✅ Бот запущен (PID: {result.stdout.strip()})")
            return True
        else:
            logger.error("❌ Бот не запущен")
            return False
    except Exception as e:
        logger.error(f"❌ Ошибка проверки процесса: {e}")
        return False

def check_disk_space() -> bool:
    """Проверка свободного места на диске"""
    try:
        import shutil
        total, used, free = shutil.disk_usage("/")
        free_gb = free // (2**30)
        if free_gb > 5:  # Минимум 5 GB свободно
            logger.info(f"✅ Свободно места: {free_gb} GB")
            return True
        else:
            logger.error(f"❌ Мало места: {free_gb} GB")
            return False
    except Exception as e:
        logger.error(f"❌ Ошибка проверки диска: {e}")
        return False

def check_logs_size() -> bool:
    """Проверка размера логов"""
    try:
        logs_dir = Path(__file__).parent / "logs"
        total_size = sum(f.stat().st_size for f in logs_dir.glob("*.log"))
        size_mb = total_size / (1024 * 1024)
        if size_mb < 100:  # Максимум 100 MB логов
            logger.info(f"✅ Размер логов: {size_mb:.1f} MB")
            return True
        else:
            logger.warning(f"⚠️ Много логов: {size_mb:.1f} MB")
            return True  # Не критично
    except Exception as e:
        logger.error(f"❌ Ошибка проверки логов: {e}")
        return False

def main():
    logger.info("=" * 50)
    logger.info("🏥 Запуск проверки здоровья...")
    
    checks = [
        ("Qdrant", check_qdrant()),
        ("Бот", check_bot_process()),
        ("Диск", check_disk_space()),
        ("Логи", check_logs_size()),
    ]
    
    all_ok = all(result for _, result in checks)
    
    logger.info("=" * 50)
    for name, result in checks:
        status = "✅" if result else "❌"
        logger.info(f"{status} {name}")
    
    if not all_ok:
        logger.error("⚠️ Обнаружены проблемы! Требуется внимание.")
        sys.exit(1)
    else:
        logger.info("🎉 Все системы в норме")
        sys.exit(0)

if __name__ == "__main__":
    main()
