from collections.abc import Sequence

from engimind.schemas.documents import DocumentChunk


def reciprocal_rank_fusion(
    ranked_lists: Sequence[list[dict[str, object]]],
    *,
    k: int = 60,
    limit: int = 5,
) -> list[dict[str, object]]:
    if k < 1 or not 1 <= limit <= 100:
        raise ValueError("k must be positive and limit must be between 1 and 100")
    fused: dict[str, dict[str, object]] = {}
    scores: dict[str, float] = {}
    methods: dict[str, set[str]] = {}
    for ranked in ranked_lists:
        for rank, item in enumerate(ranked, start=1):
            chunk = item.get("chunk")
            chunk_id = getattr(chunk, "chunk_id", None) or item.get("chunk_id")
            if not isinstance(chunk_id, str):
                continue
            scores[chunk_id] = scores.get(chunk_id, 0.0) + 1.0 / (k + rank)
            fused[chunk_id] = item
            methods.setdefault(chunk_id, set()).add(str(item.get("retrieval_method", "unknown")))
    ordered = sorted(scores, key=lambda key: (-scores[key], key))
    results = []
    for chunk_id in ordered[:limit]:
        item = dict(fused[chunk_id])
        item["chunk_id"] = chunk_id
        item["rrf_score"] = scores[chunk_id]
        item["retrieval_methods"] = sorted(methods[chunk_id])
        results.append(item)
    return results


class HybridRetriever:
    """Combine collection-scoped lexical and dense vector candidates."""

    def __init__(self, lexical_index, vector_store, embedding_provider):
        self.lexical_index = lexical_index
        self.vector_store = vector_store
        self.embedding_provider = embedding_provider

    def search(self, collection_id: str, query: str, limit: int = 5):
        lexical_hits = self.lexical_index.search(collection_id, query, limit=limit)
        vector = self.embedding_provider.embed_query(query)
        vector_hits = self.vector_store.search(
            vector,
            limit=limit,
            collection_id=collection_id,
        )
        normalised_vector_hits = []
        for hit in vector_hits:
            payload = hit.get("payload")
            if not isinstance(payload, dict):
                continue
            chunk = DocumentChunk.model_validate(payload)
            normalised_vector_hits.append(
                {
                    "chunk": chunk,
                    "score": hit.get("score", 0.0),
                    "retrieval_method": "vector",
                }
            )
        return reciprocal_rank_fusion(
            [lexical_hits, normalised_vector_hits],
            limit=limit,
        )
