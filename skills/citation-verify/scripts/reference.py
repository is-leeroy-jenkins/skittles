"""Fetch DOI metadata and save a cited source for review.

Purpose:
    Provides live Crossref metadata lookup and source download helpers. It does not judge
    whether a source supports a claim; that assessment remains manual and evidence-based.
"""

from pathlib import Path
from typing import Any, Dict
from urllib.parse import quote, urlsplit

import requests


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


def fetch_doi_metadata(doi: str, timeout_seconds: int = 20) -> Dict[str, Any]:
    """Fetch a DOI record from the Crossref REST API.

    Purpose:
        Retrieves current bibliographic metadata and returns the original Crossref record.

    Args:
        doi (str): DOI identifier, with or without the https://doi.org/ prefix.
        timeout_seconds (int): Positive request timeout in seconds. Defaults to 20.

    Returns:
        Dict[str, Any]: DOI, API source URL, and Crossref record.

    Raises:
        RuntimeError: Validation, HTTP retrieval, or response decoding fails.
    """
    try:
        throw_if("doi", doi)
        if not isinstance(doi, str):
            raise TypeError("doi must be a string.")
        if isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, int) or timeout_seconds < 1:
            raise ValueError("timeout_seconds must be a positive integer.")
        doi_value = doi.removeprefix("https://doi.org/").removeprefix("http://doi.org/")
        if not doi_value or doi_value != doi_value.strip():
            raise ValueError("doi must contain a nonblank identifier without surrounding whitespace.")
        source_url = f"https://api.crossref.org/works/{quote(doi_value, safe='')}"
        response = requests.get(source_url, timeout=timeout_seconds)
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict) or not isinstance(payload.get("message"), dict):
            raise ValueError("Crossref returned a response without a message record.")
        return {"doi": doi_value, "source_url": source_url, "record": payload["message"]}
    except Exception as error:
        raise RuntimeError(f"Unable to fetch Crossref metadata for DOI {doi!r}.") from error


def fetch_source(source_url: str, output_path: str, timeout_seconds: int = 30) -> Dict[str, Any]:
    """Download a source to a caller-selected local path for direct review.

    Purpose:
        Saves the original response bytes and reports the final URL and content type so a
        reviewer can inspect the fetched abstract, article, or PDF.

    Args:
        source_url (str): Absolute HTTP or HTTPS source URL.
        output_path (str): Destination path for the response body.
        timeout_seconds (int): Positive request timeout in seconds. Defaults to 30.

    Returns:
        Dict[str, Any]: Source URLs, HTTP status, content type, and saved file path/size.

    Raises:
        RuntimeError: Validation, HTTP retrieval, or file writing fails.
    """
    try:
        throw_if("source_url", source_url)
        throw_if("output_path", output_path)
        if not isinstance(source_url, str) or not isinstance(output_path, str):
            raise TypeError("source_url and output_path must be strings.")
        if urlsplit(source_url).scheme not in ("http", "https") or not urlsplit(source_url).netloc:
            raise ValueError("source_url must be an absolute HTTP or HTTPS URL.")
        if isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, int) or timeout_seconds < 1:
            raise ValueError("timeout_seconds must be a positive integer.")

        response = requests.get(source_url, timeout=timeout_seconds)
        response.raise_for_status()
        destination = Path(output_path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(response.content)
        return {
            "source_url": source_url,
            "final_url": response.url,
            "status_code": response.status_code,
            "content_type": response.headers.get("Content-Type", ""),
            "output_path": str(destination),
            "bytes_written": len(response.content),
        }
    except Exception as error:
        raise RuntimeError(f"Unable to fetch source from {source_url!r}.") from error
