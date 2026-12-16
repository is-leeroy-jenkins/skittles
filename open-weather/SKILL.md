---
name: open-weather
description: "Use when asked to get current or forecast conditions from Open-Meteo by place name. Resolve locations through Open-Meteo geocoding and retrieve current, hourly, or daily weather variables using configured measurement units."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: OpenWeather
---

# open-weather

## Purpose

Resolve locations through Open-Meteo geocoding and retrieve current, hourly, or daily weather variables using configured measurement units.

## Tools

- [`geocode_location.py`](scripts/geocode_location.py): Resolve a location using Open-Meteo geocoding.
- [`fetch_current.py`](scripts/fetch_current.py): Retrieve current weather by coordinates.
- [`fetch_hourly.py`](scripts/fetch_hourly.py): Retrieve hourly weather by coordinates.
- [`fetch_daily.py`](scripts/fetch_daily.py): Retrieve daily weather by coordinates.
- [`fetch.py`](scripts/fetch.py): Retrieve weather for a named location.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

## Workflow

1. Use `fetch` for automatic geocoding and select current, hourly or daily. Verify the resolved coordinates before comparing forecasts. Use historical-weather for an archived day.
2. Check the selected operation in [REFERENCE.md](references/REFERENCE.md) for required inputs and defaults. Ask for any missing identifiers before retrieval.
3. Read timezone and the matching units block. Pair each hourly or daily series with its time array. Check message if data is empty.

## Example

Run from the bundle directory with inputs for the requested task.

```python
from scripts.fetch import fetch

result = fetch( location='Berlin', mode='current' )
data = ( result or { } ).get( 'data' )
if data:
    print( result.get( 'timezone' ), data.get( 'current' ), data.get( 'current_units' ) )
else:
    print( 'No data returned' )
```

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
