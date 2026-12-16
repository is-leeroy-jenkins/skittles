---
name: astro-catalog
description: "Use when asked to compare VizieR catalog entries for a named object. Query named objects or ICRS coordinate regions through Astroquery, serialize Astropy tables into row dictionaries, and optionally retain CSV or TSV representations."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: AstroCatalog
---

# astro-catalog

## Purpose

Query named objects or ICRS coordinate regions through Astroquery, serialize Astropy tables into row dictionaries, and optionally retain CSV or TSV representations.

## Tools

- [`normalize_attribute_path.py`](scripts/normalize_attribute_path.py): Assemble a legacy attribute path.
- [`parse_argument.py`](scripts/parse_argument.py): Parse provider argument text.
- [`serialize_table.py`](scripts/serialize_table.py): Serialize an Astropy catalog table.
- [`fetch_object.py`](scripts/fetch_object.py): Query an astronomical object by name.
- [`cone_search.py`](scripts/cone_search.py): Query an astronomical coordinate cone.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

## Workflow

1. Supply a catalog ID for VizieR or omit it for SIMBAD. Resolve a name with `fetch_object`. Use `cone_search` for a sky position and radius. Select the catalog with the required measurements before serializing it.
2. Check the selected operation in [REFERENCE.md](references/REFERENCE.md) for required inputs and defaults. Ask for any missing identifiers before retrieval.
3. Count tables separately from rows. Keep catalog identifiers, coordinate frames and column units with the measurements.

## Example

Run from the bundle directory with inputs for the requested task.

```python
from scripts.fetch_object import fetch_object

result = fetch_object( name='M31', arguments='provider=vizier,catalog=VII/237' )
for table in result[ 'tables' ]:
    print( table[ 'catalog' ], table[ 'count' ] )
```

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
