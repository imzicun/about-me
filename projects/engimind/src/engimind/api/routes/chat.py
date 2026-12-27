import logging
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request

from engimind.schemas.chat import ChatRequest, ChatResponse, ToolResult

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["chat"])


def _format_tool_result(result: ToolResult) -> str:
    lines = [f"Deterministic result from {result.tool_name}:"]
    for name, value in result.outputs.items():
        if isinstance(value, list):
            lines.append(f"- {name}: {len(value)} samples returned")
            continue
        unit = result.units.get(name)
        suffix = f" {unit}" if unit else ""
        lines.append(f"- {name}: {value}{suffix}")
    if result.assumptions:
        lines.append("Assumptions: " + "; ".join(result.assumptions))
    lines.append(
        "This is an educational calculation. Check the model, units and assumptions "
        "before applying it to real equipment."
    )
    return "\n".join(lines)


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest, request: Request) -> ChatResponse:
    scoped_collection = f"{payload.workspace}:{payload.collection_id}"
    try:
        if payload.tool_invocation is not None:
            result = request.app.state.tool_registry.invoke(
                payload.tool_invocation.tool_name,
                payload.tool_invocation.arguments,
            )
            if not isinstance(result, ToolResult):
                raise HTTPException(status_code=500, detail="Tool returned an invalid result")
            response = ChatResponse(
                answer=_format_tool_result(result),
                citations=[],
                answer_status="qualified",
                tool_results=[result],
                trace_id=str(uuid4()),
            )
        else:
            orchestrator = getattr(request.app.state, "orchestrator", None)
            if orchestrator is None:
                raise HTTPException(
                    status_code=503,
                    detail=(
                        "Chat is not configured. Configure an embedding index and LLM provider; "
                        "no model-only fallback was used."
                    ),
                )
            response = orchestrator.answer(payload.question, scoped_collection)

        conversation_id = request.app.state.conversation_store.save(
            conversation_id=payload.conversation_id,
            workspace=payload.workspace,
            collection_id=scoped_collection,
            question=payload.question,
            response=response,
        )
        return response.model_copy(update={"conversation_id": conversation_id})
    except HTTPException:
        raise
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Chat request failed")
        raise HTTPException(
            status_code=503,
            detail=(
                "The retrieval or generation service is unavailable; "
                "no model-only fallback was used."
            ),
        ) from exc
