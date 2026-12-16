---
name: global-imagery
description: "Use when asked to download a dated NASA GIBS satellite image for a geographic extent. Construct WMS GetCapabilities and GetMap URLs, account for WMS version and projection axis ordering, and retrieve image files with request and output metadata."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: NASA_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: GlobalImagery
---

# global-imagery

## Purpose

Construct WMS GetCapabilities and GetMap URLs, account for WMS version and projection axis ordering, and retrieve image files with request and output metadata.

## Tools

- [`get_capabilities_url.py`](scripts/get_capabilities_url.py): Build a WMS capabilities URL.
- [`build_wms_url.py`](scripts/build_wms_url.py): Build a WMS map URL.
- [`fetch_wms_map.py`](scripts/fetch_wms_map.py): Download a GIBS map image.
- [`fetch_map_services.py`](scripts/fetch_map_services.py): Download the predefined global MODIS image.
- [`fetch_mercator_map.py`](scripts/fetch_mercator_map.py): Download the predefined Mercator Landsat image.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `NASA_API_KEY`.

## Workflow

1. Check the layer in WMS capabilities. Supply west, south, east and north in that order. Use `build_wms_url` for a link only, or `fetch_wms_map` to write a local image in a writable directory.
2. Check the selected operation in [REFERENCE.md](references/REFERENCE.md) for required inputs and defaults. Ask for any missing identifiers before retrieval.
3. Report image_path, content_type, byte count, layer, date and extent. Check the image for cloud cover or missing tiles before interpreting it.

## Example

Run from the bundle directory with inputs for the requested task.

```python
from scripts.fetch_wms_map import fetch_wms_map

result = fetch_wms_map( layer='MODIS_Terra_CorrectedReflectance_TrueColor', image_date='2024-06-01', bbox=(-78.0, 38.0, -76.0, 40.0) )
print( ( result or { } ).get( 'image_path' ) )
```

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
