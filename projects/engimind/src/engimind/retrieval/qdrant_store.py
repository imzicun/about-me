from uuid import NAMESPACE_URL, uuid5

from qdrant_client import QdrantClient, models

from engimind.schemas.documents import DocumentChunk


def point_id(chunk_id: str) -> str:
    """Map application chunk IDs to deterministic UUIDs accepted by Qdrant."""
    return str(uuid5(NAMESPACE_URL, f"engimind:{chunk_id}"))


class QdrantStore:
    def __init__(self, url: str, collection_name: str, vector_size: int = 384) -> None:
        self.client = QdrantClient(url=url)
        self.collection_name = collection_name
        self.vector_size = vector_size
        if not self.client.collection_exists(collection_name):
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(
                    size=vector_size,
                    distance=models.Distance.COSINE,
                ),
            )

    def upsert(self, chunks: list[DocumentChunk], vectors: list[list[float]]) -> int:
        if len(chunks) != len(vectors):
            raise ValueError("Each chunk must have exactly one vector")
        if any(len(vector) != self.vector_size for vector in vectors):
            raise ValueError(f"All vectors must have {self.vector_size} dimensions")
        points = [
            models.PointStruct(
                id=point_id(chunk.chunk_id),
                vector=vector,
                payload=chunk.model_dump(mode="json"),
            )
            for chunk, vector in zip(chunks, vectors, strict=True)
        ]
        if points:
            self.client.upsert(collection_name=self.collection_name, points=points, wait=True)
        return len(points)

    def delete_document(self, collection_id: str, document_id: str) -> bool:
        selector = models.Filter(
            must=[
                models.FieldCondition(
                    key="collection_id",
                    match=models.MatchValue(value=collection_id),
                ),
                models.FieldCondition(
                    key="document_id",
                    match=models.MatchValue(value=document_id),
                ),
            ]
        )
        self.client.delete(
            collection_name=self.collection_name,
            points_selector=models.FilterSelector(filter=selector),
            wait=True,
        )
        return True

    def search(self, vector: list[float], limit: int = 5, collection_id: str | None = None):
        if len(vector) != self.vector_size:
            raise ValueError(f"Query vector must have {self.vector_size} dimensions")
        if not 1 <= limit <= 100:
            raise ValueError("limit must be between 1 and 100")
        query_filter = None
        if collection_id:
            condition = models.FieldCondition(
                key="collection_id",
                match=models.MatchValue(value=collection_id),
            )
            query_filter = models.Filter(must=[condition])
        hits = self.client.query_points(
            collection_name=self.collection_name,
            query=vector,
            query_filter=query_filter,
            limit=limit,
        ).points
        return [{"payload": hit.payload, "score": hit.score} for hit in hits]
