from engimind.llm.orchestrator import AnswerOrchestrator
from engimind.schemas.documents import DocumentChunk


class FakeRetriever:
    def __init__(self, chunks):
        self.chunks = chunks

    def search(self, collection_id, query, limit=5):
        return [
            {"chunk": chunk, "score": 1.0, "retrieval_method": "lexical"}
            for chunk in self.chunks
        ]


class FakeLLM:
    def __init__(self):
        self.called = False

    def generate(self, *, system_prompt, user_prompt):
        self.called = True
        return "A proportional controller output is proportional to the error [EVIDENCE 1]."


def make_chunk():
    return DocumentChunk(
        chunk_id="doc-1:1:0",
        document_id="doc-1",
        filename="control.pdf",
        text="A proportional controller produces an output proportional to error.",
        page_number=1,
        ordinal=0,
        collection_id="course-a",
    )


def test_answer_includes_only_retrieved_source_citations():
    llm = FakeLLM()
    response = AnswerOrchestrator(FakeRetriever([make_chunk()]), llm).answer(
        "What is proportional control?", "course-a"
    )
    assert response.answer_status == "grounded"
    assert response.citations[0].chunk_id == "doc-1:1:0"
    assert llm.called


def test_unanswerable_question_abstains_without_calling_llm():
    llm = FakeLLM()
    response = AnswerOrchestrator(FakeRetriever([]), llm).answer(
        "What is the torque rating?", "course-a"
    )
    assert response.answer_status == "abstained"
    assert response.citations == []
    assert not llm.called
