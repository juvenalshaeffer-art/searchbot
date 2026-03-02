from qdrant_client import QdrantClient
from qdrant_client.http import models
from fastembed import TextEmbedding
from config import config
from utils import logger
import time

class VectorDB:
    def __init__(self):
        self.client = None
        self.embedding_model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
        self._connect()
        self._init_collection()

    def _connect(self):
        """Подключение с проверкой"""
        for attempt in range(3):
            try:
                self.client = QdrantClient(
                    url=config.QDRANT_URL,
                    api_key=config.QDRANT_API_KEY,
                    prefer_grpc=True,
                    timeout=10
                )
                self.client.get_collections()
                logger.info("✅ Подключение к Qdrant успешно")
                return
            except Exception as e:
                logger.warning(f"Попытка {attempt+1} подключения к Qdrant failed: {e}")
                time.sleep(2)
        raise ConnectionError("❌ Не удалось подключиться к Qdrant")

    def _init_collection(self):
        try:
            self.client.create_collection(
                collection_name=config.COLLECTION_NAME,
                vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE),
            )
            logger.info(f"Коллекция {config.COLLECTION_NAME} создана")
        except Exception as e:
            if "already exists" in str(e):
                pass
            else:
                raise e

    def add_documents(self, texts: list[str], metadata: dict):
        embeddings = list(self.embedding_model.embed(texts))
        points = [
            models.PointStruct(
                id=i,
                vector=embedding.tolist(),
                payload={
                    "text": text,
                    **metadata
                }
            )
            for i, (text, embedding) in enumerate(zip(texts, embeddings))
        ]
        self.client.upsert(collection_name=config.COLLECTION_NAME, points=points)
        logger.info(f"Добавлено {len(texts)} векторов")

    def search(self, query: str, limit: int = 5):
        query_embedding = list(self.embedding_model.embed([query]))[0].tolist()
        results = self.client.search(
            collection_name=config.COLLECTION_NAME,
            query_vector=query_embedding,
            limit=limit
        )
        return [
            {
                "text": hit.payload.get("text"),
                "filename": hit.payload.get("filename"),
                "score": hit.score
            }
            for hit in results
        ]

db = VectorDB()
