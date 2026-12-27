from pathlib import Path

import fitz
from docx import Document as DocxDocument


def extract_file(path: Path, suffix: str) -> list[tuple[int | None, str]]:
    suffix = suffix.lower()
    if suffix == ".pdf":
        with fitz.open(path) as pdf:
            return [(index + 1, page.get_text("text").strip()) for index, page in enumerate(pdf) if page.get_text("text").strip()]
    if suffix == ".docx":
        document = DocxDocument(path)
        text = "\n".join(paragraph.text for paragraph in document.paragraphs if paragraph.text.strip())
        return [(None, text)] if text else []
    if suffix == ".txt":
        return [(None, path.read_text(encoding="utf-8"))]
    raise ValueError("Supported formats are PDF, DOCX, and TXT")
