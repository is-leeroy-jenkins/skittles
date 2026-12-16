---
name: google-geocoding
description: "Use when asked to resolve an address, coordinates or a Google place ID. Perform forward address, reverse coordinate, and place identifier geocoding, preserving the complete decoded response and excluding the API key from returned request parameters."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: GOOGLE_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: GoogleGeocoding
---

# google-geocoding

## Purpose

Perform forward address, reverse coordinate, and place identifier geocoding, preserving the complete decoded response and excluding the API key from returned request parameters.

## Tools

- [`fetch_forward.py`](scripts/fetch_forward.py): Geocode an address or location query.
- [`fetch_reverse.py`](scripts/fetch_reverse.py): Reverse-geocode geographic coordinates.
- [`fetch_place.py`](scripts/fetch_place.py): Geocode a Google place identifier.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `GOOGLE_API_KEY`.

## Workflow

1. Use `fetch_forward` for text, `fetch_reverse` for coordinates and `fetch_place` for a place ID. Add language or region hints when needed.
2. Check the selected operation in [REFERENCE.md](references/REFERENCE.md) for required inputs and defaults. Ask for any missing identifiers before retrieval.
3. Check status and compare candidate addresses before selecting coordinates. Retain the place ID and flag partial matches.

## Example

Run from the bundle directory with inputs for the requested task.

```python
from scripts.fetch_forward import fetch_forward

result = fetch_forward( query='Arlington, Virginia, USA' )
print( ( result or { } ).get( 'results', [ ] )[ :3 ] )
```

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
