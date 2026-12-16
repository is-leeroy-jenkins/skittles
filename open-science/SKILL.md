---
name: open-science
description: "Use when asked to inspect a NASA Open Science Data Repository accession. Retrieve dataset accession records and metadata, assay, or data queries from the OSDR biodata API. Package JSON or textual responses with their endpoint and query parameters."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: OpenScience
---

# open-science

## Purpose

Retrieve dataset accession records and metadata, assay, or data queries from the OSDR biodata API. Package JSON or textual responses with their endpoint and query parameters.

## Tools

- [`validate_format.py`](scripts/validate_format.py): Validate the requested output format.
- [`coerce_response.py`](scripts/coerce_response.py): Decode an OSDR HTTP response.
- [`fetch_dataset.py`](scripts/fetch_dataset.py): Retrieve a dataset by accession.
- [`fetch_metadata.py`](scripts/fetch_metadata.py): Retrieve dataset metadata.
- [`fetch_assays.py`](scripts/fetch_assays.py): Retrieve assay information.
- [`fetch_data.py`](scripts/fetch_data.py): Retrieve OSDR data.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

## Workflow

1. Confirm the accession with `fetch_dataset`. Choose `fetch_metadata` for annotations, `fetch_assays` for experiment descriptions or `fetch_data` for the selected data format.
2. Check the selected operation in [REFERENCE.md](references/REFERENCE.md) for required inputs and defaults. Ask for any missing identifiers before retrieval.
3. Identify accession, study title and assay identifiers. Distinguish study metadata from the underlying measurements.

## Example

Run from the bundle directory with inputs for the requested task.

```python
from scripts.fetch_dataset import fetch_dataset

result = fetch_dataset( accession='OSD-1' )
data = ( result or { } ).get( 'data' )
print( str( data )[ :500 ] if data else 'No data returned' )
```

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
