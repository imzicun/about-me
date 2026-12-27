from engimind.evaluation.metrics import (
    citation_precision,
    citation_support_precision,
    citation_support_recall,
    recall_at_k,
    reciprocal_rank,
)


def test_recall_at_k_measures_relevant_chunk_retrieval():
    assert recall_at_k(["a", "b", "c"], {"b", "x"}, 2) == 0.5


def test_reciprocal_rank_uses_first_relevant_result():
    assert reciprocal_rank(["x", "b", "a"], {"a", "b"}) == 0.5


def test_citation_precision_counts_supported_citations():
    assert citation_precision(["a", "b", "fake"], {"a", "b"}) == 2 / 3


def test_citation_support_precision_uses_human_labelled_evidence():
    assert citation_support_precision(["a", "b", "unsupported"], {"a", "b"}) == 2 / 3


def test_citation_support_recall_measures_coverage_of_labelled_evidence():
    assert citation_support_recall(["a"], {"a", "b"}) == 0.5


def test_empty_citation_support_metrics_have_explicit_edge_cases():
    assert citation_support_precision([], set()) == 1.0
    assert citation_support_precision([], {"a"}) == 0.0
    assert citation_support_recall([], set()) == 1.0
    assert citation_support_recall(["a"], set()) == 0.0
