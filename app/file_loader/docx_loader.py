from __future__ import annotations

from io import BytesIO

try:
    from docx import Document
except Exception:  # pragma: no cover
    Document = None


def extract_text_from_docx(content: bytes) -> str:
    if Document is None:
        raise RuntimeError("python-docx is required for DOCX analysis. Install with: pip install python-docx")

    document = Document(BytesIO(content))
    return "\n".join(paragraph.text for paragraph in document.paragraphs if paragraph.text).strip()
