---
name: socrata-data
description: "Use when asked to inspect a public Socrata portal dataset or query rows using its identifier. Retrieve dataset metadata or rows through Socrata-style portal endpoints, applying optional SoQL clauses and pagination and sending the configured application token when present."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: SOCRATA_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: Socrata
---

# socrata-data

## Purpose

Retrieve dataset metadata or rows through Socrata-style portal endpoints, applying optional SoQL clauses and pagination and sending the configured application token when present.

## Tools

- [`normalize_domain.py`](scripts/normalize_domain.py): Normalize a portal domain.
- [`normalize_dataset_id.py`](scripts/normalize_dataset_id.py): Normalize a dataset identifier.
- [`fetch_metadata.py`](scripts/fetch_metadata.py): Retrieve dataset metadata.
- [`fetch_rows.py`](scripts/fetch_rows.py): Retrieve dataset rows.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `SOCRATA_API_KEY`.

## Workflow

1. Pair the portal hostname with the dataset ID. Read metadata for API field names, then use `fetch_rows` with a bounded selection and stable ordering for pagination.
2. Check the selected operation in [REFERENCE.md](references/REFERENCE.md) for required inputs and defaults. Ask for any missing identifiers before retrieval.
3. Report dataset title, retrieval scope and returned row count. Check field types and distinguish a limited page from the portal total.

## Example

Run from the bundle directory with inputs for the requested task.

```python
from scripts.fetch_metadata import fetch_metadata

result = fetch_metadata( domain='data.cityofnewyork.us', dataset_id='erm2-nwe9' )
data = ( result or { } ).get( 'data' )
if data:
    print( data.get( 'name' ), data.get( 'rowsUpdatedAt' ) )
    for column in data.get( 'columns', [ ] )[ :5 ]:
        print( column.get( 'fieldName' ), column.get( 'dataTypeName' ) )
else:
    print( 'No data returned' )
```

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
