---
name: nasa-firms
description: "Use when asked to retrieve satellite fire detections for a region. Retrieve CSV area detections and sensor data-availability records through NASA FIRMS, validate source and geographic filters, shape records, and redact the map-key path segment in returned URLs."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: FIRMS_MAP_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: Firms
---

# nasa-firms

## Purpose

Retrieve CSV area detections and sensor data-availability records through NASA FIRMS, validate source and geographic filters, shape records, and redact the map-key path segment in returned URLs.

## Tools

- [`validate_source.py`](scripts/validate_source.py): Validate a FIRMS product source.
- [`validate_sensor.py`](scripts/validate_sensor.py): Validate a FIRMS sensor selector.
- [`validate_area_coordinates.py`](scripts/validate_area_coordinates.py): Validate the FIRMS geographic selector.
- [`csv_to_rows.py`](scripts/csv_to_rows.py): Parse FIRMS CSV records.
- [`summarize_rows.py`](scripts/summarize_rows.py): Summarize shaped FIRMS records.
- [`fetch_area.py`](scripts/fetch_area.py): Retrieve FIRMS area fire-detection records.
- [`fetch_data_availability.py`](scripts/fetch_data_availability.py): Retrieve FIRMS sensor data availability.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `FIRMS_MAP_KEY`.

## Workflow

1. Check `fetch_data_availability` for the sensor and dates. Supply west, south, east and north to `fetch_area`. Use `csv_to_rows` only for existing CSV text.
2. Check the selected operation in [REFERENCE.md](references/REFERENCE.md) for required inputs and defaults. Ask for any missing identifiers before retrieval.
3. Report sensor, acquisition time and confidence. Multiple hotspots can represent one incident and a detection does not confirm a wildfire.

## Example

Run from the bundle directory with inputs for the requested task.

```python
from scripts.fetch_area import fetch_area

result = fetch_area( source='VIIRS_SNPP_NRT', area_coordinates='-78,38,-76,40', day_range=1 )
rows = ( result or { } ).get( 'rows', [ ] )
print( ( result or { } ).get( 'summary' ), rows[ :3 ] )
```

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
