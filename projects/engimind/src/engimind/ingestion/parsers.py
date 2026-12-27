from pathlib import Path

import fitz
from docx import Document as DocxDocument


def extract_file(path: Path, suffix: str) -> list[tuple[int | None, str]]:
    suffix = suffix.lower()
    if suffix == ".pdf":
        with fitz.open(path) as pdf:
            pages = []
            for index, page in enumerate(pdf):
                text = page.get_text("text").strip()
                if text:
                    pages.append((index + 1, text))
            return pages
    if suffix == ".docx":
        document = DocxDocument(path)
        paragraphs = (
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        )
        text = "\n".join(paragraphs)
        return [(None, text)] if text else []
    if suffix == ".txt":
        return [(None, path.read_text(encoding="utf-8"))]
    raise ValueError("Supported formats are PDF, DOCX, and TXT")
