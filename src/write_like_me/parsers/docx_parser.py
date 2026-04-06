"""Word document (.docx) parser."""

from pathlib import Path


def extract_text(file_path: Path) -> str:
    """Extract plain text from a .docx file."""
    import docx

    doc = docx.Document(str(file_path))
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n\n".join(paragraphs)
