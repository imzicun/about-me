from engimind.evaluation.metrics import recall_at_k, reciprocal_rank


def evaluate_retriever(retriever, records: list[dict[str, object]], k: int = 5):
    if not records:
        raise ValueError("Benchmark dataset must contain at least one record")
    recalls = []
    reciprocal_ranks = []
    for record in records:
        question = record.get("question")
        collection_id = record.get("collection_id")
        expected = record.get("expected_chunk_ids", [])
        if not isinstance(question, str) or not isinstance(collection_id, str):
            raise ValueError("Each benchmark record needs question and collection_id strings")
        if not isinstance(expected, list) or not all(isinstance(item, str) for item in expected):
            raise ValueError("expected_chunk_ids must be a list of strings")
        hits = retriever.search(collection_id, question, limit=k)
        retrieved_ids = [
            str(item.get("chunk_id") or getattr(item.get("chunk"), "chunk_id", ""))
            for item in hits
        ]
        relevant = set(expected)
        recalls.append(recall_at_k(retrieved_ids, relevant, k))
        reciprocal_ranks.append(reciprocal_rank(retrieved_ids, relevant))
    return {
        "queries": len(records),
        "k": k,
        "recall_at_k": sum(recalls) / len(recalls),
        "mean_reciprocal_rank": sum(reciprocal_ranks) / len(reciprocal_ranks),
    }
