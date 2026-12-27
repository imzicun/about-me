from engimind.retrieval.embeddings import LocalHashEmbedding


def test_embedding_is_stable_across_instances():
    first = LocalHashEmbedding().embed_query("PID controller")
    second = LocalHashEmbedding().embed_query("PID controller")
    assert first == second


def test_embedding_has_configured_dimension():
    assert len(LocalHashEmbedding(dimensions=64).embed_query("motor")) == 64
