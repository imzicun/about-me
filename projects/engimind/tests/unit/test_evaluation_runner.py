from engimind.evaluation.runner import evaluate_retriever


class FakeRetriever:
    def search(self, collection_id, query, limit=5):
        return [{"chunk_id": "relevant-1"}, {"chunk_id": "other"}]


def test_runner_reports_recall_and_mrr_for_answerable_records():
    records = [{
        "question": "What is PID?",
        "collection_id": "control",
        "expected_chunk_ids": ["relevant-1", "relevant-2"],
        "answerable": True,
    }]
    result = evaluate_retriever(FakeRetriever(), records, k=2)
    assert result["queries"] == 1
    assert result["answerable_queries"] == 1
    assert result["unanswerable_queries"] == 0
    assert result["recall_at_k"] == 0.5
    assert result["mean_reciprocal_rank"] == 1.0


def test_unanswerable_queries_do_not_inflate_retrieval_metrics():
    records = [
        {
            "question": "What is PID?",
            "collection_id": "control",
            "expected_chunk_ids": ["relevant-1"],
            "answerable": True,
        },
        {
            "question": "What is the motor rated torque?",
            "collection_id": "control",
            "expected_chunk_ids": [],
            "answerable": False,
        },
    ]
    result = evaluate_retriever(FakeRetriever(), records, k=2)
    assert result["queries"] == 2
    assert result["answerable_queries"] == 1
    assert result["unanswerable_queries"] == 1
    assert result["recall_at_k"] == 1.0
    assert result["mean_reciprocal_rank"] == 1.0


def test_all_unanswerable_dataset_reports_zero_retrieval_scores():
    records = [{
        "question": "Unknown specification?",
        "collection_id": "control",
        "expected_chunk_ids": [],
        "answerable": False,
    }]
    result = evaluate_retriever(FakeRetriever(), records, k=2)
    assert result["answerable_queries"] == 0
    assert result["unanswerable_queries"] == 1
    assert result["recall_at_k"] == 0.0
    assert result["mean_reciprocal_rank"] == 0.0
