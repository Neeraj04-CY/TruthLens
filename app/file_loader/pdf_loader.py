from __future__ import annotations

from io import BytesIO

try:
    from PyPDF2 import PdfReader
except Exception:  # pragma: no cover
    PdfReader = None


def extract_text_from_pdf(content: bytes) -> str:
    if PdfReader is None:
        raise RuntimeError("PyPDF2 is required for PDF analysis. Install with: pip install PyPDF2")

    reader = PdfReader(BytesIO(content))
    parts = []
    for page in reader.pages:
        parts.append(page.extract_text() or "")
    return "\n".join(parts).strip()
