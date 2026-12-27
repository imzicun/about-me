from engimind.schemas.chat import ChatResponse
from engimind.storage.conversations import SQLiteConversationStore


def test_conversation_round_trip_and_delete(tmp_path):
    store = SQLiteConversationStore(tmp_path / "conversations.sqlite3")
    response = ChatResponse(
        answer="A proportional controller is proportional to error.",
        citations=[],
        answer_status="grounded",
        trace_id="trace-1",
    )
    conversation_id = store.save(
        conversation_id=None,
        workspace="student",
        collection_id="student:control",
        question="What is proportional control?",
        response=response,
    )
    records = store.list_messages(conversation_id)
    assert len(records) == 1
    assert records[0]["question"] == "What is proportional control?"
    assert store.delete(conversation_id) is True
    assert store.list_messages(conversation_id) == []
