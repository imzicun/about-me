from collections.abc import Sequence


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
