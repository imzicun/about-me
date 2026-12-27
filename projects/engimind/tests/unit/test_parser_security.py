import pytest

from engimind.ingestion.parsers import extract_file


def test_pdf_extension_with_non_pdf_content_is_rejected(tmp_path):
    source = tmp_path / "fake.pdf"
    source.write_text("this is not a PDF", encoding="utf-8")
    with pytest.raises(ValueError, match="does not match"):
        extract_file(source, ".pdf")


def test_invalid_utf8_text_is_rejected(tmp_path):
    source = tmp_path / "invalid.txt"
    source.write_bytes(b"\xff\xfe\xfa")
    with pytest.raises(ValueError, match="UTF-8"):
        extract_file(source, ".txt")
