"""Read text from PDF files."""
import re
from io import BytesIO

from pypdf import PdfReader


def clean_text(text: str) -> str:
    """Remove extra space. Short text means fewer tokens."""
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t\u00a0]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n", text)
    return text.strip()


def read_pdf(data: bytes) -> str:
    """Return the text of a PDF. Return an empty string if the PDF has no text."""
    reader = PdfReader(BytesIO(data))
    pages = [(page.extract_text() or "") for page in reader.pages]
    return clean_text("\n".join(pages))
