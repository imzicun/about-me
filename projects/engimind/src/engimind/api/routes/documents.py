from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile

from engimind.ingestion.service import ingest_path

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("")
async def upload_document(
    request: Request,
    workspace: str = Form(...),
    collection_id: str = Form(...),
    file: UploadFile = File(...),
):
    if workspace not in {"student", "professional"}:
        raise HTTPException(status_code=422, detail="Unsupported workspace")
    settings = request.app.state.settings
    content = await file.read(settings.max_upload_bytes + 1)
    if len(content) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail="File exceeds configured upload limit")
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".pdf", ".docx", ".txt"}:
        raise HTTPException(status_code=415, detail="Supported formats: PDF, DOCX, TXT")
    with NamedTemporaryFile(suffix=suffix) as temporary:
        temporary.write(content)
        temporary.flush()
        try:
            result = ingest_path(
                Path(temporary.name),
                workspace=workspace,
                collection_id=collection_id,
            )
        except (ValueError, OSError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
    return result
