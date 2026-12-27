from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile

from engimind.ingestion.service import ingest_path_with_chunks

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
    if not collection_id.strip():
        raise HTTPException(status_code=422, detail="collection_id must not be blank")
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
            result, chunks = ingest_path_with_chunks(
                Path(temporary.name),
                workspace=workspace,
                collection_id=collection_id,
            )
            request.app.state.document_index.add_chunks(chunks)
        except (ValueError, OSError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
    return result


@router.delete("/{document_id}")
def delete_document(document_id: str, collection_id: str, request: Request):
    if not collection_id.strip():
        raise HTTPException(status_code=422, detail="collection_id must not be blank")
    deleted = request.app.state.document_index.delete_document(
        collection_id,
        document_id,
    )
    return {"document_id": document_id, "collection_id": collection_id, "deleted_chunks": deleted}
