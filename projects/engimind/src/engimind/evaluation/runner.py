from engimind.evaluation.metrics import recall_at_k, reciprocal_rank


def evaluate_retriever(retriever, records: list[dict[str, object]], k: int = 5):
    """Evaluate ranking quality and report retrieval behaviour on unanswerable queries.

    The unanswerable retrieval rate is diagnostic: a non-empty result is not
    necessarily evidence that answers the question. It must not be interpreted
    as an answerability or abstention accuracy score.
    """
    if not records:
        raise ValueError("Benchmark dataset must contain at least one record")
    if not 1 <= k <= 100:
        raise ValueError("k must be between 1 and 100")

    recalls = []
    reciprocal_ranks = []
    answerable_queries = 0
    unanswerable_queries = 0
    retrieved_queries = 0
    unanswerable_retrieved_queries = 0

    for record in records:
        question = record.get("question")
        collection_id = record.get("collection_id")
        expected = record.get("expected_chunk_ids", [])
        answerable = record.get("answerable", bool(expected))
        if not isinstance(question, str) or not isinstance(collection_id, str):
            raise ValueError("Each benchmark record needs question and collection_id strings")
        if not isinstance(expected, list) or not all(isinstance(item, str) for item in expected):
            raise ValueError("expected_chunk_ids must be a list of strings")
        if not isinstance(answerable, bool):
            raise ValueError("answerable must be a boolean when provided")
        if answerable and not expected:
            raise ValueError("Answerable records must include expected_chunk_ids")
        if not answerable and expected:
            raise ValueError("Unanswerable records must not include expected_chunk_ids")

        hits = retriever.search(collection_id, question, limit=k)
        if hits:
            retrieved_queries += 1
            if not answerable:
                unanswerable_retrieved_queries += 1

        if not answerable:
            unanswerable_queries += 1
            continue

        answerable_queries += 1
        retrieved_ids = [
            str(item.get("chunk_id") or getattr(item.get("chunk"), "chunk_id", ""))
            for item in hits
        ]
        relevant = set(expected)
        recalls.append(recall_at_k(retrieved_ids, relevant, k))
        reciprocal_ranks.append(reciprocal_rank(retrieved_ids, relevant))

    return {
        "queries": len(records),
        "answerable_queries": answerable_queries,
        "unanswerable_queries": unanswerable_queries,
        "retrieved_queries": retrieved_queries,
        "k": k,
        "recall_at_k": sum(recalls) / len(recalls) if recalls else 0.0,
        "mean_reciprocal_rank": (
            sum(reciprocal_ranks) / len(reciprocal_ranks) if reciprocal_ranks else 0.0
        ),
        "empty_result_rate": (len(records) - retrieved_queries) / len(records),
        "unanswerable_retrieval_rate": (
            unanswerable_retrieved_queries / unanswerable_queries
            if unanswerable_queries else 0.0
        ),
    }
