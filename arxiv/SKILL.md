---
name: arxiv
description: "Use when asked to find preprints on a research question. Configure and invoke LangChain ArxivRetriever for scholarly search, using constructor defaults unless per-request overrides are supplied."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: ArXiv
---

# arxiv

## Purpose

Configure and invoke LangChain ArxivRetriever for scholarly search, using constructor defaults unless per-request overrides are supplied.

## Tools

- [`fetch.py`](scripts/fetch.py): Retrieve scholarly documents from arXiv.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

## Workflow

1. Start with abstracts. Request full documents only for shortlisted papers when the PDF reader is available.
2. Check the selected operation in [REFERENCE.md](references/REFERENCE.md) for required inputs and defaults. Ask for any missing identifiers before retrieval.
3. Cite title, version or identifier and publication date from metadata. Label abstract-only findings and avoid implying peer review.

## Example

Run from the bundle directory with inputs for the requested task.

```python
from scripts.fetch import fetch

result = fetch( question='graph neural networks', max_documents=3, full_documents=False )
for document in result or [ ]:
    print( document.metadata.get( 'title', '' ), document.page_content[ :300 ] )
```

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
