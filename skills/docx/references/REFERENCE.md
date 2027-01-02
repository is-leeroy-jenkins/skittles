# DOCX Python Helper Reference

## scripts/document.py

- throw_if(name, value): Reject a missing or blank required value.
- create_document(file_path, title, paragraphs): Create a new DOCX with a title and plain paragraphs. Existing destinations are replaced.
- read_document(file_path): Return paragraph text and table cell text in document order.

The helpers do not implement tracked changes, comments, run-level XML edits, or layout preservation for existing documents.
