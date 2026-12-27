from engimind.retrieval.hybrid import reciprocal_rank_fusion


def test_rrf_merges_ranked_lists_and_deduplicates_chunks():
    vector = [{"chunk_id": "a"}, {"chunk_id": "b"}]
    lexical = [{"chunk_id": "b"}, {"chunk_id": "c"}]
    merged = reciprocal_rank_fusion([vector, lexical])
    assert [item["chunk_id"] for item in merged] == ["b", "a", "c"]


def test_rrf_empty_inputs_return_empty_list():
    assert reciprocal_rank_fusion([[], []]) == []
