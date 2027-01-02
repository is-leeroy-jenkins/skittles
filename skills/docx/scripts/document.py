"""Create and read basic Word documents.

Purpose:
    Exposes small, reusable document operations through python-docx. The helpers cover
    plain paragraphs and tables; native Word features remain available for advanced edits.
"""

from pathlib import Path
from typing import Any, Dict, List

from docx import Document


def throw_if(name: str, value: object) -> None:
    """Reject a required argument that is missing or blank.

    Purpose:
        Centralizes the required-value guard used by this module.

    Args:
        name (str): Argument name included in the error.
        value (object): Argument value to check.

    Returns:
        None: Raises when the required value is unusable.

    Raises:
        ValueError: The value is None, blank, or an empty collection.
    """
    if value is None or isinstance(value, str) and not value.strip():
        raise ValueError(f'Argument "{name}" cannot be empty.')
    if isinstance(value, (list, tuple, dict, set)) and not value:
        raise ValueError(f'Argument "{name}" cannot be empty.')


def create_document(file_path: str, title: str, paragraphs: List[str]) -> str:
    """Create a simple DOCX with a title and body paragraphs.

    Purpose:
        Creates a new Word document from plain text and saves it to the requested path.

    Args:
        file_path (str): Destination path ending in .docx. Existing files are replaced.
        title (str): Nonblank document title.
        paragraphs (List[str]): One or more nonblank paragraph strings.

    Returns:
        str: The destination path used to save the document.

    Raises:
        RuntimeError: Validation or document creation fails.
    """
    try:
        throw_if("file_path", file_path)
        throw_if("title", title)
        throw_if("paragraphs", paragraphs)
        if not isinstance(file_path, str):
            raise TypeError("file_path must be a string.")
        if not isinstance(title, str):
            raise TypeError("title must be a string.")
        if not isinstance(paragraphs, list) or any(not isinstance(text, str) for text in paragraphs):
            raise TypeError("paragraphs must be a list of strings.")
        if any(not text.strip() for text in paragraphs):
            raise ValueError("paragraphs cannot contain blank values.")

        destination = Path(file_path)
        if destination.suffix.lower() != ".docx":
            raise ValueError("file_path must have a .docx extension.")
        destination.parent.mkdir(parents=True, exist_ok=True)

        document = Document()
        document.add_heading(title, level=0)
        for text in paragraphs:
            document.add_paragraph(text)
        document.save(destination)
        return str(destination)
    except Exception as error:
        raise RuntimeError(f"Unable to create DOCX at {file_path!r}.") from error


def read_document(file_path: str) -> Dict[str, Any]:
    """Read paragraph and table text from a DOCX file.

    Purpose:
        Extracts text while preserving paragraph order and table row structure.

    Args:
        file_path (str): Existing .docx file path.

    Returns:
        Dict[str, Any]: Document title, paragraph text, and table cell text.

    Raises:
        RuntimeError: Validation or document reading fails.
    """
    try:
        throw_if("file_path", file_path)
        if not isinstance(file_path, str):
            raise TypeError("file_path must be a string.")
        source = Path(file_path)
        if source.suffix.lower() != ".docx":
            raise ValueError("file_path must have a .docx extension.")
        if not source.is_file():
            raise FileNotFoundError(f"DOCX file does not exist: {source}")

        document = Document(source)
        paragraphs = [paragraph.text for paragraph in document.paragraphs]
        tables = [
            [[cell.text for cell in row.cells] for row in table.rows]
            for table in document.tables
        ]
        return {"paragraphs": paragraphs, "tables": tables}
    except Exception as error:
        raise RuntimeError(f"Unable to read DOCX at {file_path!r}.") from error
