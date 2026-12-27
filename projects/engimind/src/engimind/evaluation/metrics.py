def recall_at_k(
    retrieved_chunk_ids: list[str], relevant_chunk_ids: set[str], k: int
) -> float:
    if k < 1:
        raise ValueError("k must be positive")
    if not relevant_chunk_ids:
        return 0.0
    found = set(retrieved_chunk_ids[:k]) & relevant_chunk_ids
    return len(found) / len(relevant_chunk_ids)


def reciprocal_rank(retrieved_chunk_ids: list[str], relevant_chunk_ids: set[str]) -> float:
    if not relevant_chunk_ids:
        return 0.0
    for rank, chunk_id in enumerate(retrieved_chunk_ids, start=1):
        if chunk_id in relevant_chunk_ids:
            return 1.0 / rank
    return 0.0


def citation_precision(cited_chunk_ids: list[str], retrieved_chunk_ids: set[str]) -> float:
    """Measure citation provenance: the fraction of cited IDs present in retrieval.

    This does not establish that a cited passage semantically supports a claim;
    use citation_support_precision with human-labelled evidence for that.
    """
    if not cited_chunk_ids:
        return 1.0 if not retrieved_chunk_ids else 0.0
    supported = sum(
        chunk_id in retrieved_chunk_ids for chunk_id in cited_chunk_ids
    )
    return supported / len(cited_chunk_ids)


def citation_support_precision(
    cited_chunk_ids: list[str], supporting_chunk_ids: set[str]
) -> float:
    """Fraction of emitted citations that match human-labelled supporting chunks."""
    if not cited_chunk_ids:
        return 1.0 if not supporting_chunk_ids else 0.0
    supported = sum(chunk_id in supporting_chunk_ids for chunk_id in cited_chunk_ids)
    return supported / len(cited_chunk_ids)


def citation_support_recall(
    cited_chunk_ids: list[str], supporting_chunk_ids: set[str]
) -> float:
    """Fraction of human-labelled supporting chunks included in the citations."""
    if not supporting_chunk_ids:
        return 1.0 if not cited_chunk_ids else 0.0
    return len(set(cited_chunk_ids) & supporting_chunk_ids) / len(supporting_chunk_ids)
