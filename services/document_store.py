from typing import Optional
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams, Distance


class DocumentStore:
    
    def __init__(self, url: str = "http://localhost:6333", collection_name: str = "demo_collection"):
        self.collection_name = collection_name
        self._client: Optional[QdrantClient] = None
        self._is_ready = False
        self._documents: list[str] = []  # In-memory fallback
        
        try:
            self._client = QdrantClient(url)
            if not self._client.collection_exists(collection_name):
                self._client.create_collection(
                    collection_name=collection_name,
                    vectors_config=VectorParams(size=128, distance=Distance.COSINE)
                )
            self._is_ready = True
        except Exception as e:
            print(f"⚠️  Qdrant error: {e}. Falling back to in-memory list.")
            self._is_ready = False
    
    def add_document(self, text: str, embedding: list[float]) -> int:
        if self._is_ready and self._client:
            doc_id = self._client.count(collection_name=self.collection_name).count
            payload = {"text": text}
            self._client.upsert(
                collection_name=self.collection_name,
                points=[PointStruct(id=doc_id, vector=embedding, payload=payload)]
            )
            return doc_id
        else:
            # Fallback to in-memory
            doc_id = len(self._documents)
            self._documents.append(text)
            return doc_id
    
    def search(self, query_embedding: list[float], limit: int = 2) -> list[str]:
        if self._is_ready and self._client:
            hits = self._client.query_points(
                collection_name=self.collection_name,
                query=query_embedding,
                limit=limit
            ).points
            
            results = []
            for hit in hits:
                if hit.payload and "text" in hit.payload:
                    results.append(hit.payload["text"])
            return results
        else:
            # If Qdrant is not ready, fallback to in-memory
            if not self._documents:
                return []
            return self._documents[:limit]
    
    def count(self) -> int:
        if self._is_ready and self._client:
            return self._client.count(collection_name=self.collection_name).count
        else:
            return len(self._documents)
    
    def is_ready(self) -> bool:
        return self._is_ready
