import pytest
from pydantic import ValidationError

from engimind.schemas.chat import ChatRequest


def test_chat_request_rejects_blank_question():
    with pytest.raises(ValidationError):
        ChatRequest(question=" ", workspace="student", collection_id="course-1")


def test_chat_request_accepts_supported_workspace():
    request = ChatRequest(
        question="Explain PID control",
        workspace="student",
        collection_id="course-1",
    )
    assert request.workspace == "student"
