"""Document parsers for extracting plain text from various file formats."""

from pathlib import Path

from write_like_me.parsers.text_parser import extract_text as _extract_text
from write_like_me.parsers.docx_parser import extract_text as _extract_docx
from write_like_me.parsers.pdf_parser import extract_text as _extract_pdf

SUPPORTED_EXTENSIONS = {".txt", ".md", ".docx", ".pdf"}

_PARSERS = {
    ".txt": _extract_text,
    ".md": _extract_text,
    ".docx": _extract_docx,
    ".pdf": _extract_pdf,
}


def parse_file(file_path: Path) -> str:
    """Extract plain text from a supported file type."""
    ext = file_path.suffix.lower()
    parser = _PARSERS.get(ext)
    if parser is None:
        raise ValueError(f"Unsupported file type: {ext}")
    return parser(file_path)


def find_samples(path: Path) -> list[Path]:
    """Find all supported files in a path (file or directory)."""
    if path.is_file():
        if path.suffix.lower() in SUPPORTED_EXTENSIONS:
            return [path]
        return []
    return sorted(
        f for f in path.rglob("*") if f.suffix.lower() in SUPPORTED_EXTENSIONS
    )
