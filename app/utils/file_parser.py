from __future__ import annotations

from pathlib import Path

from app.file_loader.docx_loader import extract_text_from_docx
from app.file_loader.pdf_loader import extract_text_from_pdf
from app.file_loader.txt_loader import extract_text_from_txt


def parse_file_content(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".txt":
        return extract_text_from_txt(content)
    if suffix == ".pdf":
        return extract_text_from_pdf(content)
    if suffix == ".docx":
        return extract_text_from_docx(content)
    raise ValueError(f"Unsupported file type: {suffix}")
