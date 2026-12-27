from fastapi.testclient import TestClient

from engimind.api.app import create_app
from engimind.config import Settings
from engimind.schemas.chat import ChatResponse


class FakeOrchestrator:
    def answer(self, question, collection_id):
        return ChatResponse(
            answer="Evidence-based answer.",
            citations=[],
            answer_status="abstained",
            trace_id="trace-123",
        )


def test_chat_persists_history_and_returns_conversation_id(tmp_path):
    client = TestClient(create_app(
        settings=Settings(data_dir=tmp_path),
        orchestrator=FakeOrchestrator(),
    ))
    response = client.post(
        "/chat",
        json={
            "question": "What is a motor?",
            "workspace": "student",
            "collection_id": "robotics",
        },
    )
    assert response.status_code == 200
    conversation_id = response.json()["conversation_id"]
    assert conversation_id
