from engimind.retrieval.qdrant_store import QdrantStore


class FakeClient:
    def __init__(self):
        self.calls = []

    def delete(self, **kwargs):
        self.calls.append(kwargs)


def test_delete_document_filters_by_document_and_collection():
    store = QdrantStore.__new__(QdrantStore)
    store.client = FakeClient()
    store.collection_name = "engimind"
    deleted = store.delete_document("student:control", "doc-123")
    assert deleted is True
    call = store.client.calls[0]
    assert call["collection_name"] == "engimind"
    conditions = call["points_selector"].filter.must
    assert {condition.key: condition.match.value for condition in conditions} == {
        "document_id": "doc-123",
        "collection_id": "student:control",
    }
