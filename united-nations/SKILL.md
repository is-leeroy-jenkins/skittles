---
name: united-nations
description: "Use when asked to retrieve a UNdata listing or a known relative SDMX query. Retrieve content from the configured UNdata download handler or an appended relative query path, decoding JSON responses and preserving other content as text."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: UnitedNations
---

# united-nations

## Purpose

Retrieve content from the configured UNdata download handler or an appended relative query path, decoding JSON responses and preserving other content as text.

## Tools

- [`normalize_query_path.py`](scripts/normalize_query_path.py): Normalize a relative resource path.
- [`fetch_datasets.py`](scripts/fetch_datasets.py): Retrieve content from the configured UNdata catalog URL.
- [`fetch_sdmx_query.py`](scripts/fetch_sdmx_query.py): Retrieve content using an appended UNdata query path.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

## Workflow

1. Check `fetch_datasets` for available content. Use `fetch_sdmx_query` only with a confirmed relative path and the requested series dimensions.
2. Check the selected operation in [REFERENCE.md](references/REFERENCE.md) for required inputs and defaults. Ask for any missing identifiers before retrieval.
3. Check whether data contains structured records or text. Retain geography, series, unit and reference year. Report a landing page as such.

## Example

Run from the bundle directory with inputs for the requested task.

```python
from scripts.fetch_datasets import fetch_datasets

result = fetch_datasets( )
data = ( result or { } ).get( 'data' )
print( str( data )[ :500 ] if data else 'No data returned' )
```

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
