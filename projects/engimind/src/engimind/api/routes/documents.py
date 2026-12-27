from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, Query, Request, UploadFile

from engimind.ingestion.service import ingest_path_with_chunks

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("")
async def upload_document(
    request: Request,
    workspace: Annotated[str, Form()],
    collection_id: Annotated[str, Form()],
    file: Annotated[UploadFile, File()],
):
    if workspace not in {"student", "professional"}:
        raise HTTPException(status_code=422, detail="Unsupported workspace")
    if not collection_id.strip():
        raise HTTPException(status_code=422, detail="collection_id must not be blank")
    scoped_collection = f"{workspace}:{collection_id}"
    settings = request.app.state.settings
    content = await file.read(settings.max_upload_bytes + 1)
    if len(content) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail="File exceeds configured upload limit")
    filename = Path(file.filename or "upload").name
    suffix = Path(filename).suffix.lower()
    if suffix not in {".pdf", ".docx", ".txt"}:
        raise HTTPException(status_code=415, detail="Supported formats: PDF, DOCX, TXT")
    with NamedTemporaryFile(suffix=suffix) as temporary:
        temporary.write(content)
        temporary.flush()
        try:
            result, chunks = ingest_path_with_chunks(
                Path(temporary.name),
                workspace=workspace,
                collection_id=scoped_collection,
                filename=filename,
            )
        except (ValueError, OSError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

        vector_store = request.app.state.vector_store
        embedding_provider = request.app.state.embedding_provider
        vectors_indexed = False
        try:
            if vector_store is not None and embedding_provider is not None and chunks:
                vectors = embedding_provider.embed_documents(
                    [chunk.text for chunk in chunks]
                )
                vector_store.upsert(chunks, vectors)
                vectors_indexed = True
            request.app.state.document_index.add_chunks(chunks)
        except Exception as exc:
            if vectors_indexed:
                try:
                    vector_store.delete_document(scoped_collection, result.document.document_id)
                except Exception:
                    # The original indexing failure remains the primary error.
                    pass
            raise HTTPException(
                status_code=503,
                detail=(
                    "Document indexing failed. The upload was not accepted; "
                    "check the indexing services before retrying."
                ),
            ) from exc
    return result


@router.delete("/{document_id}")
def delete_document(
    document_id: str,
    request: Request,
    collection_id: str,
    workspace: str = Query(...),
):
    if workspace not in {"student", "professional"}:
        raise HTTPException(status_code=422, detail="Unsupported workspace")
    if not collection_id.strip():
        raise HTTPException(status_code=422, detail="collection_id must not be blank")
    scoped_collection = f"{workspace}:{collection_id}"
    vector_store = request.app.state.vector_store
    if vector_store is not None:
        try:
            vector_store.delete_document(scoped_collection, document_id)
        except Exception as exc:
            raise HTTPException(
                status_code=503,
                detail=(
                    "Vector deletion failed. The lexical document index was left intact; "
                    "retry deletion after the vector service is available."
                ),
            ) from exc
    deleted = request.app.state.document_index.delete_document(
        scoped_collection,
        document_id,
    )
    return {
        "document_id": document_id,
        "collection_id": collection_id,
        "workspace": workspace,
        "deleted_chunks": deleted,
    }
