---
name: docx
description: "Use this skill whenever the user wants to create, read, edit, or manipulate Word documents (.docx files) or Word templates (.dotx files). Triggers include: any mention of 'Word doc', 'word document', '.docx', '.dotx', or requests to produce professional documents with formatting like tables of contents, headings, page numbers, or letterheads. Also use when extracting or reorganizing content from .docx or .dotx files, inserting or replacing images in documents, performing find-and-replace in Word files, working with tracked changes or comments, or converting content into a polished Word document. If the user asks for a 'report', 'memo', 'letter', 'template', or similar deliverable as a Word or .docx file, use this skill. Do NOT use for PDFs, spreadsheets, Google Docs, or general coding tasks unrelated to document generation."
license: MIT
metadata:
  version: "1.0"
  skill-author: Terry D. Eppler
---

# DOCX creation, editing, and analysis

A `.docx` is a ZIP archive of XML files. Choose your approach by task:

| Task | Approach |
|---|---|
| **Create** a new document | Write a `docx` (npm) script — see gotchas below |
| **Edit** an existing document | `unzip` → edit `word/document.xml` → `zip` (docx-js cannot open existing files) |
| **Read** content | `pandoc -t markdown file.docx` |

> Script paths below are relative to this skill's directory.

## Creating with docx-js — gotchas

Check whether `docx` is available in the active Node environment. If it is missing, install it there with `npm install docx` before writing the generator. The model knows the API; these are the footguns:

- **Page size defaults to A4.** For US Letter set `page: { size: { width: 12240, height: 15840 } }` (DXA; 1440 = 1″).
- **Landscape:** pass portrait dimensions and `orientation: PageOrientation.LANDSCAPE` — docx-js swaps width/height internally.
- **Tables need dual widths:** set `columnWidths` on the table AND `width` on every cell, both in `WidthType.DXA` (PERCENTAGE breaks in Google Docs). Column widths must sum to the table width.
- **Table shading:** use `ShadingType.CLEAR`, never `SOLID` (renders black).
- **Lists:** never insert `•` literally; use a `numbering` config with `LevelFormat.BULLET`.
- **`ImageRun` requires `type:`** (`"png"`, `"jpg"`, …).
- **`PageBreak` must be inside a `Paragraph`.**
- **Never use `\n`** — use separate `Paragraph` elements.
- **TOC:** headings must use built-in `HeadingLevel.*`; custom heading styles need `outlineLevel` set or they won't appear.
- **Don't use a table as a horizontal rule** — use a paragraph bottom border instead.
- **Dot-leader / right-aligned-on-same-line:** use `PositionalTab` (`alignment: PositionalTabAlignment.RIGHT`, `leader: PositionalTabLeader.DOT`) inside a `TextRun`, not literal `.` or space padding.

## Verify the output

After writing a `.docx`, render it and look at it:

```bash
mkdir -p rendered
soffice --headless --convert-to pdf --outdir rendered output.docx
pdftoppm -jpeg -r 100 rendered/output.pdf page
ls page-*.jpg   # then Read the images
```

`pdftoppm` zero-pads page numbers to the width of the page count (`page-01.jpg`…`page-12.jpg`).

## Editing existing documents

Legacy `.doc` files must be converted first with LibreOffice: `soffice --headless --convert-to docx --outdir converted file.doc`.

```bash
python -m zipfile -e doc.docx unpacked/
# Edit only the required package parts; preserve XML namespaces and ordering.
# Search text across all runs in each paragraph; Word may split visible text across runs.
(cd unpacked && rm -f ../out.docx && zip -Xr ../out.docx .)
unzip -t out.docx   # ZIP integrity only; this is not OOXML schema validation
mkdir -p rendered
soffice --headless --convert-to pdf --outdir rendered out.docx
# Inspect every rendered page before delivery.
```

Word splits visible text across many `<w:r>` runs (including revision and spell-check markers), so search logical paragraph text across its runs. This skill does not include a run-merging or OOXML validation helper; do not assume text matches can be replaced as one contiguous XML string.

**Tracked changes:** Use Word's Review > Track Changes feature when available. For programmatic OOXML edits,
preserve existing revision markup and validate the final document in Word; this repository does
not include a tracked-change validation helper.

To accept tracked changes, use Word's Review controls on a copy of the document. This repository does not include an automated tracked-change acceptance utility.

Accepting revisions can change paragraph and list structure. Review the accepted copy in Word
and inspect the rendered pages; do not assume removing deleted runs also removes paragraph
marks or empty list items.

## Comments

Use Word's native Review > New Comment feature to create and anchor comments. This repository
does not include a comments-generation helper. OOXML comments require coordinated package
parts and range markers; editing only `comments.xml` will not create a visible anchored comment.

## Dependencies

`docx` (npm, install in the active Node environment if missing) · `pandoc` · LibreOffice (`soffice`) · `pdftoppm` (Poppler).

---
