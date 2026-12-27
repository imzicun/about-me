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


def test_list_conversations_is_scoped_and_returns_latest_summary(tmp_path):
    store = SQLiteConversationStore(tmp_path / "conversations.sqlite3")
    response = ChatResponse(
        answer="The result is 42.",
        citations=[],
        answer_status="grounded",
        trace_id="trace-1",
    )
    first = store.save(
        conversation_id="conversation-a",
        workspace="student",
        collection_id="student:robotics",
        question="First question",
        response=response,
    )
    store.save(
        conversation_id=first,
        workspace="student",
        collection_id="student:robotics",
        question="Follow-up question",
        response=response,
    )
    store.save(
        conversation_id="conversation-b",
        workspace="professional",
        collection_id="professional:robotics",
        question="Other workspace",
        response=response,
    )

    conversations = store.list_conversations(
        workspace="student",
        collection_id="student:robotics",
    )

    assert len(conversations) == 1
    assert conversations[0]["conversation_id"] == "conversation-a"
    assert conversations[0]["message_count"] == 2
    assert conversations[0]["last_question"] == "Follow-up question"


def test_scoped_message_read_does_not_leak_other_collection(tmp_path):
    store = SQLiteConversationStore(tmp_path / "conversations.sqlite3")
    response = ChatResponse(
        answer="Private answer",
        citations=[],
        answer_status="grounded",
        trace_id="trace-1",
    )
    store.save(
        conversation_id="shared-id",
        workspace="student",
        collection_id="student:one",
        question="Question one",
        response=response,
    )
    store.save(
        conversation_id="shared-id",
        workspace="student",
        collection_id="student:two",
        question="Question two",
        response=response,
    )

    records = store.get_messages(
        "shared-id",
        workspace="student",
        collection_id="student:one",
    )

    assert len(records) == 1
    assert records[0]["question"] == "Question one"
