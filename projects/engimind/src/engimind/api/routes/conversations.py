import csv
import io
import json

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import Response

router = APIRouter(prefix="/conversations", tags=["conversation history"])


def _spreadsheet_safe(value: object) -> str:
    """Neutralise formula-like values before placing user text in CSV exports."""
    text = str(value)
    if text.lstrip().startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + text
    return text


def _scoped_messages(request: Request, conversation_id: str, workspace: str, collection_id: str):
    scoped_collection = f"{workspace}:{collection_id}"
    messages = request.app.state.conversation_store.get_messages(
        conversation_id,
        workspace=workspace,
        collection_id=scoped_collection,
    )
    if not messages:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return messages


@router.get("")
def list_conversations(
    request: Request,
    workspace: str,
    collection_id: str,
    limit: int = Query(default=50, ge=1, le=200),
) -> dict[str, object]:
    scoped_collection = f"{workspace}:{collection_id}"
    conversations = request.app.state.conversation_store.list_conversations(
        workspace=workspace,
        collection_id=scoped_collection,
        limit=limit,
    )
    return {"conversations": conversations}


@router.get("/{conversation_id}")
def read_conversation(
    conversation_id: str,
    request: Request,
    workspace: str,
    collection_id: str,
) -> dict[str, object]:
    messages = _scoped_messages(request, conversation_id, workspace, collection_id)
    return {"conversation_id": conversation_id, "messages": messages}


@router.get("/{conversation_id}/export")
def export_conversation(
    conversation_id: str,
    request: Request,
    workspace: str,
    collection_id: str,
    format: str = Query(default="json", pattern="^(json|csv)$"),
) -> Response:
    messages = _scoped_messages(request, conversation_id, workspace, collection_id)
    if format == "json":
        content = json.dumps(
            {"conversation_id": conversation_id, "messages": messages},
            ensure_ascii=False,
            indent=2,
        )
        media_type = "application/json"
        filename = f"engimind-{conversation_id}.json"
    else:
        output = io.StringIO(newline="")
        writer = csv.writer(output)
        writer.writerow(
            ["created_at", "workspace", "collection_id", "question", "answer", "answer_status"]
        )
        for message in messages:
            response_data = message["response"]
            writer.writerow(
                [
                    message["created_at"],
                    message["workspace"],
                    message["collection_id"],
                    _spreadsheet_safe(message["question"]),
                    _spreadsheet_safe(response_data.get("answer", "")),
                    response_data.get("answer_status", ""),
                ]
            )
        content = output.getvalue()
        media_type = "text/csv"
        filename = f"engimind-{conversation_id}.csv"

    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
