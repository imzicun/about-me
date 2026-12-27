from fastapi import APIRouter, HTTPException, Request

from engimind.schemas.chat import ToolResult
from engimind.schemas.tools import ToolInvocation

router = APIRouter(prefix="/tools", tags=["engineering tools"])


@router.post("/run", response_model=ToolResult)
def run_tool(payload: ToolInvocation, request: Request) -> ToolResult:
    registry = request.app.state.tool_registry
    try:
        result = registry.invoke(payload.tool_name, payload.arguments)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if not isinstance(result, ToolResult):
        raise HTTPException(status_code=500, detail="Tool returned an invalid result")
    return result
