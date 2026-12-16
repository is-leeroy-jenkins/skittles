---
name: wikipedia
description: "Use when asked to retrieve encyclopedia articles for a topic in a selected language. Construct and invoke LangChain WikipediaRetriever to obtain article documents with configurable language, document limit, and metadata options."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: Wikipedia
---

# wikipedia

## Purpose

Construct and invoke LangChain WikipediaRetriever to obtain article documents with configurable language, document limit, and metadata options.

## Tools

- [`fetch.py`](scripts/fetch.py): Retrieve Wikipedia article documents.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

## Workflow

1. Choose the language first and retrieve a small candidate set. Resolve ambiguous titles against the requested topic before summarizing.
2. Check the selected operation in [REFERENCE.md](references/REFERENCE.md) for required inputs and defaults. Ask for any missing identifiers before retrieval.
3. Cite each selected title and source URL from metadata. Distinguish a disambiguation entry from an article about the requested subject.

## Example

Run from the bundle directory with inputs for the requested task.

```python
from scripts.fetch import fetch

result = fetch( question='Solar eclipse', language='en', max_documents=2 )
for document in result or [ ]:
    print( document.metadata.get( 'title', '' ), document.page_content[ :300 ] )
```

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
