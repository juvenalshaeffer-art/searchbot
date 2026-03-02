#!/usr/bin/env python3
"""Тест подключения к Qdrant Cloud"""

from qdrant_client import QdrantClient
from qdrant_client.http import models
import os
from dotenv import load_dotenv

load_dotenv()

URL = os.getenv("QDRANT_URL")
API_KEY = os.getenv("QDRANT_API_KEY")
COLLECTION = os.getenv("QDRANT_COLLECTION_NAME", "documents_catalog")

print(f"🔗 Подключение к {URL}...")

try:
    client = QdrantClient(url=URL, api_key=API_KEY, prefer_grpc=False)
    
    # Проверка соединения
    collections = client.get_collections()
    print("✅ Подключение успешно!")
    print(f"📦 Существующие коллекции: {[c.name for c in collections.collections]}")
    
    # Создание коллекции если нет
    if COLLECTION not in [c.name for c in collections.collections]:
        print(f"🆕 Создаю коллекцию '{COLLECTION}'...")
        client.create_collection(
            collection_name=COLLECTION,
            vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE),
        )
        print(f"✅ Коллекция '{COLLECTION}' создана!")
    
    # Тестовая запись
    print("🧪 Тестовая запись...")
    client.upsert(
        collection_name=COLLECTION,
        points=[
            models.PointStruct(
                id=999,
                vector=[0.1] * 384,
                payload={"test": "hello", "source": "connection_check"}
            )
        ]
    )
    print("✅ Тестовая запись успешна!")
    
    # Тестовый поиск
    print("🔍 Тестовый поиск...")
    results = client.search(
        collection_name=COLLECTION,
        query_vector=[0.1] * 384,
        limit=1
    )
    print(f"✅ Найдено {len(results)} результатов")
    
    # Очистка теста
    client.delete(
        collection_name=COLLECTION,
        points_selector=models.PointIdsList(points=[999])
    )
    
    print("\n🎉 Все тесты пройдены! Бот готов к работе с Qdrant Cloud.")
    
except Exception as e:
    print(f"❌ Ошибка: {e}")
    print("\n💡 Возможные причины:")
    print("   • Неверный API_KEY или URL")
    print("   • Кластер еще не активен (подождите 2-3 мин после создания)")
    print("   • Блокировка фаерволом (проверьте исходящий порт 443)")
