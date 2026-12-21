"""Step 1: read text from PDF, DOCX, or TXT files."""
from pathlib import Path

import docx
import pdfplumber

SUPPORTED = {".pdf", ".docx", ".txt"}


def extract_text(path) -> str:
    """Return the raw text of a notes file. Raises ValueError on bad input."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED:
        raise ValueError(f"Unsupported file type: {suffix or 'no extension'}")

    if suffix == ".pdf":
        with pdfplumber.open(path) as pdf:
            text = "\n".join((page.extract_text() or "") for page in pdf.pages)
        if not text.strip():
            raise ValueError(
                "No text found. The PDF may be scanned; upload a text-based PDF."
            )
        return text

    if suffix == ".docx":
        document = docx.Document(path)
        lines = []
        for para in document.paragraphs:
            text = para.text.strip()
            if not text:
                continue
            style_name = para.style.name if para.style is not None else ""
            if style_name.startswith("Heading"):
                lines.append(f"# {text}")
            else:
                lines.append(text)
        return "\n".join(lines)

    return path.read_text(encoding="utf-8", errors="ignore")
