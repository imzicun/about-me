from engimind.retrieval.qdrant_store import point_id


def test_point_id_is_valid_stable_uuid():
    first = point_id("doc-1:2:3")
    assert first == point_id("doc-1:2:3")
    assert len(first) == 36
