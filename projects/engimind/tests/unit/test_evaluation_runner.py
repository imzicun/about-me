from engimind.evaluation.runner import evaluate_retriever


class FakeRetriever:
    def search(self, collection_id, query, limit=5):
        return [{"chunk_id": "relevant-1"}, {"chunk_id": "other"}]


def test_runner_reports_recall_and_mrr_for_benchmark_records():
    records = [{
        "question": "What is PID?",
        "collection_id": "control",
        "expected_chunk_ids": ["relevant-1", "relevant-2"],
    }]
    result = evaluate_retriever(FakeRetriever(), records, k=2)
    assert result["queries"] == 1
    assert result["recall_at_k"] == 0.5
    assert result["mean_reciprocal_rank"] == 1.0
