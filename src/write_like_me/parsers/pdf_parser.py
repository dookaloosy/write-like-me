"""PDF file parser."""

from pathlib import Path


def extract_text(file_path: Path) -> str:
    """Extract plain text from a PDF file."""
    import pdfplumber

    pages = []
    with pdfplumber.open(str(file_path)) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                pages.append(text)
    return "\n\n".join(pages)
