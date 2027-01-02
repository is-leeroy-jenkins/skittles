"""Create and read basic PowerPoint presentations.

Purpose:
    Exposes plain-text slide creation and extraction through python-pptx. Rich charts,
    layout editing, and OOXML transformations should use the specialized workflows in the
    skill guide.
"""

from pathlib import Path
from typing import Any, Dict, List

from pptx import Presentation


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


def create_presentation(file_path: str, title: str, slide_titles: List[str], slide_bodies: List[str]) -> str:
    """Create a title slide followed by plain-text content slides.

    Purpose:
        Writes a basic .pptx from matching slide-title and slide-body lists.

    Args:
        file_path (str): Destination path ending in .pptx. Existing files are replaced.
        title (str): Nonblank title for the opening slide.
        slide_titles (List[str]): Nonblank title for each content slide.
        slide_bodies (List[str]): Nonblank body text matching slide_titles by position.

    Returns:
        str: The destination path used to save the presentation.

    Raises:
        RuntimeError: Validation or presentation creation fails.
    """
    try:
        throw_if("file_path", file_path)
        throw_if("title", title)
        throw_if("slide_titles", slide_titles)
        throw_if("slide_bodies", slide_bodies)
        if not isinstance(file_path, str) or not isinstance(title, str):
            raise TypeError("file_path and title must be strings.")
        if not isinstance(slide_titles, list) or not isinstance(slide_bodies, list):
            raise TypeError("slide_titles and slide_bodies must be lists of strings.")
        if any(not isinstance(text, str) or not text.strip() for text in slide_titles + slide_bodies):
            raise ValueError("Slide titles and bodies must be nonblank strings.")
        if len(slide_titles) != len(slide_bodies):
            raise ValueError("slide_titles and slide_bodies must have the same length.")

        destination = Path(file_path)
        if destination.suffix.lower() != ".pptx":
            raise ValueError("file_path must have a .pptx extension.")
        destination.parent.mkdir(parents=True, exist_ok=True)

        presentation = Presentation()
        title_slide = presentation.slides.add_slide(presentation.slide_layouts[0])
        title_slide.shapes.title.text = title
        for slide_title, slide_body in zip(slide_titles, slide_bodies):
            slide = presentation.slides.add_slide(presentation.slide_layouts[1])
            slide.shapes.title.text = slide_title
            slide.placeholders[1].text = slide_body
        presentation.save(destination)
        return str(destination)
    except Exception as error:
        raise RuntimeError(f"Unable to create PPTX at {file_path!r}.") from error


def read_presentation(file_path: str) -> Dict[str, Any]:
    """Extract slide titles and visible text from a PPTX file.

    Purpose:
        Reads text from each slide in presentation order without changing the source file.

    Args:
        file_path (str): Existing .pptx file path.

    Returns:
        Dict[str, Any]: Slide count and ordered slide records containing visible text.

    Raises:
        RuntimeError: Validation or presentation reading fails.
    """
    try:
        throw_if("file_path", file_path)
        if not isinstance(file_path, str):
            raise TypeError("file_path must be a string.")
        source = Path(file_path)
        if source.suffix.lower() != ".pptx":
            raise ValueError("file_path must have a .pptx extension.")
        if not source.is_file():
            raise FileNotFoundError(f"PPTX file does not exist: {source}")

        presentation = Presentation(source)
        slides = []
        for slide in presentation.slides:
            text = [shape.text for shape in slide.shapes if shape.has_text_frame and shape.text.strip()]
            slides.append({"text": text})
        return {"slide_count": len(slides), "slides": slides}
    except Exception as error:
        raise RuntimeError(f"Unable to read PPTX at {file_path!r}.") from error
