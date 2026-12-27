from pathlib import Path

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


class EmptyRetriever:
    def search(self, collection_id, query, limit=5):
        return []


def test_runner_reports_empty_results_and_unanswerable_retrieval_rate():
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
    assert result["retrieved_queries"] == 2
    assert result["empty_result_rate"] == 0.0
    assert result["unanswerable_retrieval_rate"] == 1.0


def test_empty_retriever_reports_all_queries_without_hits():
    records = [
        {
            "question": "What is PID?",
            "collection_id": "control",
            "expected_chunk_ids": ["relevant-1"],
            "answerable": True,
        },
        {
            "question": "Unknown specification?",
            "collection_id": "control",
            "expected_chunk_ids": [],
            "answerable": False,
        },
    ]
    result = evaluate_retriever(EmptyRetriever(), records, k=2)
    assert result["retrieved_queries"] == 0
    assert result["empty_result_rate"] == 1.0
    assert result["unanswerable_retrieval_rate"] == 0.0


def test_bundled_benchmark_labels_match_seeded_demo_corpus(tmp_path):
    from engimind.evaluation.dataset import load_jsonl
    from engimind.ingestion.chunking import chunk_text
    from engimind.storage.sqlite_index import SQLiteDocumentIndex

    demo_text = (
        "PID control basics. A proportional controller produces a control signal "
        "proportional to the current error. Increasing proportional gain generally "
        "increases response speed but can increase overshoot."
    )
    chunks = chunk_text(
        demo_text,
        document_id="engimind-demo",
        filename="control_basics.txt",
        page_number=None,
        collection_id="control-demo",
    )
    index = SQLiteDocumentIndex(tmp_path / "benchmark.sqlite3")
    index.add_chunks(chunks)
    dataset = load_jsonl(
        Path(__file__).parents[2] / "benchmarks" / "questions.jsonl"
    )

    result = evaluate_retriever(index, dataset, k=5)
    assert result["answerable_queries"] == 1
    assert result["unanswerable_queries"] == 1
    assert result["recall_at_k"] == 1.0
    assert result["mean_reciprocal_rank"] == 1.0
    assert result["unanswerable_retrieval_rate"] == 0.0
