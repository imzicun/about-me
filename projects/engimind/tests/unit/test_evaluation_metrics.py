from engimind.evaluation.metrics import (
    citation_precision,
    recall_at_k,
    reciprocal_rank,
)


def test_recall_at_k_measures_relevant_chunk_retrieval():
    assert recall_at_k(["a", "b", "c"], {"b", "x"}, 2) == 0.5


def test_reciprocal_rank_uses_first_relevant_result():
    assert reciprocal_rank(["x", "b", "a"], {"a", "b"}) == 0.5


def test_citation_precision_counts_supported_citations():
    assert citation_precision(["a", "b", "fake"], {"a", "b"}) == 2 / 3
