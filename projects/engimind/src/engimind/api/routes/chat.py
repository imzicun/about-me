import logging

from fastapi import APIRouter, HTTPException, Request

from engimind.schemas.chat import ChatRequest, ChatResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest, request: Request) -> ChatResponse:
    orchestrator = getattr(request.app.state, "orchestrator", None)
    if orchestrator is None:
        raise HTTPException(
            status_code=503,
            detail="Chat is not configured. Configure an embedding index and LLM provider.",
        )
    scoped_collection = f"{payload.workspace}:{payload.collection_id}"
    try:
        return orchestrator.answer(payload.question, scoped_collection)
    except Exception as exc:
        logger.exception("Chat request failed")
        raise HTTPException(
            status_code=503,
            detail=(
                "The retrieval or generation service is unavailable; "
                "no model-only fallback was used."
            ),
        ) from exc
