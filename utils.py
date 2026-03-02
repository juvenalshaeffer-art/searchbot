import logging
from logging.handlers import RotatingFileHandler
from config import config

def setup_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, config.LOG_LEVEL))
    
    # Формат
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Консоль
    ch = logging.StreamHandler()
    ch.setFormatter(formatter)
    logger.addHandler(ch)
    
    # Файл с ротацией (10МБ, 5 файлов)
    fh = RotatingFileHandler(
        config.LOGS_DIR / f"{name}.log",
        maxBytes=10*1024*1024,
        backupCount=5
    )
    fh.setFormatter(formatter)
    logger.addHandler(fh)
    
    return logger

logger = setup_logger("bot")
