from dataclasses import asdict
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Annotated

from fastapi import APIRouter, File, HTTPException, Request, UploadFile

from engimind.ingestion.csv import inspect_csv

router = APIRouter(prefix="/analysis", tags=["engineering data analysis"])


@router.post("/csv")
async def analyse_csv_upload(
    request: Request,
    file: Annotated[UploadFile, File()],
) -> dict[str, object]:
    filename = Path(file.filename or "upload").name
    if Path(filename).suffix.lower() != ".csv":
        raise HTTPException(status_code=415, detail="Only .csv files are supported")

    max_bytes = request.app.state.settings.max_upload_bytes
    content = await file.read(max_bytes + 1)
    if len(content) > max_bytes:
        raise HTTPException(status_code=413, detail="File exceeds configured upload limit")

    with NamedTemporaryFile(suffix=".csv") as temporary:
        temporary.write(content)
        temporary.flush()
        try:
            profile = inspect_csv(Path(temporary.name))
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    return {"filename": filename, **asdict(profile)}
