"""Plain text and markdown file parser."""

from pathlib import Path


def extract_text(file_path: Path) -> str:
    """Read plain text from a .txt or .md file."""
    return file_path.read_text(encoding="utf-8")
