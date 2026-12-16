---
name: star-map
description: "Use when asked to obtain a Sky-Map link or locate available snapshot formats. Request interactive sky-map pages by object or coordinates and retrieve snapshot pages containing links to available image formats."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: StarMap
---

# star-map

## Purpose

Request interactive sky-map pages by object or coordinates and retrieve snapshot pages containing links to available image formats.

## Tools

- [`extract_links.py`](scripts/extract_links.py): Extract image-format links from HTML.
- [`fetch_object_link.py`](scripts/fetch_object_link.py): Retrieve an interactive object map page.
- [`fetch_coordinate_link.py`](scripts/fetch_coordinate_link.py): Retrieve an interactive coordinate map page.
- [`fetch_snapshot.py`](scripts/fetch_snapshot.py): Retrieve snapshot image links.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

## Workflow

1. Use `fetch_object_link` for a known name or `fetch_coordinate_link` for a position. Use `fetch_snapshot` and `extract_links` to locate available image formats.
2. Check the selected operation in [REFERENCE.md](references/REFERENCE.md) for required inputs and defaults. Ask for any missing identifiers before retrieval.
3. Return the interactive URL and zoom or the requested snapshot link. An HTML preview does not confirm that an image was downloaded.

## Example

Run from the bundle directory with inputs for the requested task.

```python
from scripts.fetch_object_link import fetch_object_link

result = fetch_object_link( name='M31' )
print( ( result or { } ).get( 'interactive_url' ) )
```

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
