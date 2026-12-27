from pathlib import Path
from zipfile import BadZipFile, is_zipfile

import pymupdf
from docx import Document as DocxDocument


def extract_file(path: Path, suffix: str) -> list[tuple[int | None, str]]:
    suffix = suffix.lower()
    if suffix == ".pdf":
        header = path.read_bytes()[:1024]
        if b"%PDF-" not in header:
            raise ValueError("File content does not match the .pdf extension")
        try:
            with pymupdf.open(path) as pdf:
                if pdf.needs_pass:
                    raise ValueError("Encrypted PDFs are not supported")
                pages = []
                for index, page in enumerate(pdf):
                    text = page.get_text("text").strip()
                    if text:
                        pages.append((index + 1, text))
                return pages
        except ValueError:
            raise
        except Exception as exc:
            raise ValueError("Could not safely parse this PDF file") from exc
    if suffix == ".docx":
        if not is_zipfile(path):
            raise ValueError("File content does not match the .docx extension")
        try:
            document = DocxDocument(path)
        except (BadZipFile, KeyError, ValueError) as exc:
            raise ValueError("Could not safely parse this DOCX file") from exc
        paragraphs = (
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        )
        text = "\n".join(paragraphs)
        return [(None, text)] if text else []
    if suffix == ".txt":
        try:
            return [(None, path.read_text(encoding="utf-8"))]
        except UnicodeDecodeError as exc:
            raise ValueError("Text files must use UTF-8 encoding") from exc
    raise ValueError("Supported formats are PDF, DOCX, and TXT")
