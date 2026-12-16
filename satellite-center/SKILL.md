---
name: satellite-center
description: "Use when asked to identify SSCWeb observatories before requesting spacecraft positions. Retrieve observatory and ground-station inventories through SscWs and spacecraft location data through the SSC REST service, retaining the returned dictionaries and checking reported provider status."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: SatelliteCenter
---

# satellite-center

## Purpose

Retrieve observatory and ground-station inventories through SscWs and spacecraft location data through the SSC REST service, retaining the returned dictionaries and checking reported provider status.

## Tools

- [`fetch_observatories.py`](scripts/fetch_observatories.py): Retrieve the spacecraft observatory inventory.
- [`fetch_ground_stations.py`](scripts/fetch_ground_stations.py): Retrieve the ground-station inventory.
- [`fetch_locations.py`](scripts/fetch_locations.py): Retrieve spacecraft location data.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

## Workflow

1. Use `fetch_observatories` to find spacecraft IDs and coverage. Choose `fetch_ground_stations` for terrestrial sites or `fetch_locations` for an orbit interval.
2. Check the selected operation in [REFERENCE.md](references/REFERENCE.md) for required inputs and defaults. Ask for any missing identifiers before retrieval.
3. Retain the observatory identifier and availability window. Label positions with time and coordinate system when retrieved.

## Example

Run from the bundle directory with inputs for the requested task.

```python
from scripts.fetch_observatories import fetch_observatories

result = fetch_observatories( )
print( ( result or { } ).get( 'Observatory', [ ] )[ :3 ] )
```

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
