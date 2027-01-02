# Citation Verification Python Helper Reference

## scripts/reference.py

- throw_if(name, value): Reject a missing or blank required value.
- fetch_doi_metadata(doi, timeout_seconds=20): Retrieve the current Crossref record for a DOI.
- fetch_source(source_url, output_path, timeout_seconds=30): Download response bytes to the selected path and return HTTP/source metadata.

These helpers retrieve material; they do not assess claim support or replace the manual-first evidence protocol. Respect source access permissions and server Retry-After instructions.
