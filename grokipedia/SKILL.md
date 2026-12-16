---
name: grokipedia
description: "Use when asked to find a Grokipedia article by topic or retrieve a known page. Invoke GrokipediaClient search and get_page operations and package their responses with request metadata and a configured-key indicator."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: XAI_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: Grokipedia
---

# grokipedia

## Purpose

Invoke GrokipediaClient search and get_page operations and package their responses with request metadata and a configured-key indicator.

## Tools

- [`fetch_search.py`](scripts/fetch_search.py): Search Grokipedia pages.
- [`fetch_page.py`](scripts/fetch_page.py): Retrieve a Grokipedia page.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `XAI_API_KEY`.

## Workflow

1. Search by topic and compare candidate titles. Use `fetch_page` with the selected page identifier. Advance offset for more candidates.
2. Check the selected operation in [REFERENCE.md](references/REFERENCE.md) for required inputs and defaults. Ask for any missing identifiers before retrieval.
3. Identify the selected article and link. Distinguish search excerpts from page content and attribute claims to the article.

## Example

Run from the bundle directory with inputs for the requested task.

```python
from scripts.fetch_search import fetch_search

result = fetch_search( query='Solar System', limit=3 )
data = ( result or { } ).get( 'data' )
print( str( data )[ :500 ] if data else 'No data returned' )
```

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
