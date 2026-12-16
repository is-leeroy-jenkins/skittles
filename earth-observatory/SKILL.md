---
name: earth-observatory
description: "Use when asked to browse NASA EONET events by category or source. Retrieve natural events, categories, sources, and imagery-layer metadata through the NASA EONET v3 API, packaging the selected collection with request metadata."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: EarthObservatory
---

# earth-observatory

## Purpose

Retrieve natural events, categories, sources, and imagery-layer metadata through the NASA EONET v3 API, packaging the selected collection with request metadata.

## Tools

- [`fetch_events.py`](scripts/fetch_events.py): Retrieve natural events.
- [`fetch_categories.py`](scripts/fetch_categories.py): Retrieve event categories.
- [`fetch_sources.py`](scripts/fetch_sources.py): Retrieve event sources.
- [`fetch_layers.py`](scripts/fetch_layers.py): Retrieve imagery-layer metadata.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

## Workflow

1. Resolve category and source IDs with `fetch_categories` and `fetch_sources`. Use `fetch_layers` for map overlays and `fetch_events` for incidents.
2. Check the selected operation in [REFERENCE.md](references/REFERENCE.md) for required inputs and defaults. Ask for any missing identifiers before retrieval.
3. Report event titles, identifiers and dated geometries. Check status and date filters before describing an event as ongoing.

## Example

Run from the bundle directory with inputs for the requested task.

```python
from scripts.fetch_events import fetch_events

result = fetch_events( status='open', limit=5 )
print( ( result or { } ).get( 'events', [ ] )[ :3 ] )
```

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
