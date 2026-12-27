from qdrant_client import QdrantClient, models

from engimind.schemas.documents import DocumentChunk


class QdrantStore:
    def __init__(self, url: str, collection_name: str, vector_size: int = 384) -> None:
        self.client = QdrantClient(url=url)
        self.collection_name = collection_name
        self.vector_size = vector_size
        if not self.client.collection_exists(collection_name):
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(size=vector_size, distance=models.Distance.COSINE),
            )

    def upsert(self, chunks: list[DocumentChunk], vectors: list[list[float]]) -> int:
        if len(chunks) != len(vectors):
            raise ValueError("Each chunk must have exactly one vector")
        points = [
            models.PointStruct(
                id=chunk.chunk_id,
                vector=vector,
                payload=chunk.model_dump(mode="json"),
            )
            for chunk, vector in zip(chunks, vectors, strict=True)
        ]
        if points:
            self.client.upsert(collection_name=self.collection_name, points=points, wait=True)
        return len(points)

    def search(self, vector: list[float], limit: int = 5, collection_id: str | None = None):
        query_filter = None
        if collection_id:
            query_filter = models.Filter(
                must=[models.FieldCondition(key="collection_id", match=models.MatchValue(value=collection_id))]
            )
        hits = self.client.query_points(
            collection_name=self.collection_name,
            query=vector,
            query_filter=query_filter,
            limit=limit,
        ).points
        return [{"payload": hit.payload, "score": hit.score} for hit in hits]
