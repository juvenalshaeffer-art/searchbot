from config import config

print("✅ Конфигурация загружена:")
print(f"   • BOT_TOKEN: {'✓' if config.BOT_TOKEN else '✗'}")
print(f"   • ADMIN_IDS: {config.ADMIN_IDS}")
print(f"   • QDRANT_URL: {config.QDRANT_URL}")
print(f"   • LOG_LEVEL: {config.LOG_LEVEL}")
