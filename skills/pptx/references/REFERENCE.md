# PPTX Python Helper Reference

## scripts/presentation.py

- throw_if(name, value): Reject a missing or blank required value.
- create_presentation(file_path, title, slide_titles, slide_bodies): Create an opening title slide and plain title/body slides. Existing destinations are replaced.
- read_presentation(file_path): Return visible shape text grouped by slide.

These helpers do not implement chart authoring, template editing, slide duplication, notes, comments, or low-level OOXML changes. Use the presentation workflow in SKILL.md for those operations.
