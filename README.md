# Skittles

![Skittles](resources/images/skittles.png)

Skittles is a collection of 48 standalone [Agent Skills](https://agentskills.io/specification) for finding, retrieving, and analyzing data. Each bundle lives in its own directory and includes a `SKILL.md` guide, Python tools in `scripts/`, a function reference, and a list of dependencies.

## Quick start

Choose a bundle from the [skill index](#skill-index). For an agent host, point it at the bundle directory or copy the complete directory into its configured skills location. Keep the scripts and references together.

To call a tool directly, start in the repository root with a Python 3.11 virtual environment active. Install the selected bundle’s dependencies from its own directory. The root `requirements.txt` contains documentation and formatting tools.

```powershell
Set-Location .\arxiv
python -m pip install -r requirements.txt
python
```

In the Python session, search for up to three papers and print their titles.

```python
from scripts.fetch import fetch

documents = fetch( question='urban air quality', max_documents=3 )
for document in documents or []:
    print( document.metadata.get( 'Title', 'Untitled' ) )
```

Start a fresh Python session when switching bundles because several use the same module names. Check the selected bundle’s reference for inputs, credentials, and return types. Keep credentials out of logs and respect provider quotas. Where available, use the processing tools on existing records to avoid repeating network requests.

## Skill index

| A–G | G–S | S–W |
| --- | --- | --- |
| [air-now](#air-now) | [grokipedia](#grokipedia) | [star-chart](#star-chart) |
| [arxiv](#arxiv) | [health-data](#health-data) | [star-map](#star-map) |
| [astro-catalog](#astro-catalog) | [historical-weather](#historical-weather) | [the-news](#the-news) |
| [astro-query](#astro-query) | [internet-archive](#internet-archive) | [tides-and-currents](#tides-and-currents) |
| [climate-data](#climate-data) | [nasa-firms](#nasa-firms) | [united-nations](#united-nations) |
| [earth-observatory](#earth-observatory) | [national-map](#national-map) | [us-census](#us-census) |
| [eo-net](#eo-net) | [naval-observatory](#naval-observatory) | [us-congress](#us-congress) |
| [epa-envirofacts](#epa-envirofacts) | [nearby-objects](#nearby-objects) | [usgs-earthquakes](#usgs-earthquakes) |
| [global-health](#global-health) | [open-aq](#open-aq) | [usgs-science-base](#usgs-science-base) |
| [global-imagery](#global-imagery) | [open-science](#open-science) | [usgs-water-data](#usgs-water-data) |
| [google-drive](#google-drive) | [open-sky](#open-sky) | [uv-index](#uv-index) |
| [google-geocoding](#google-geocoding) | [open-weather](#open-weather) | [web-crawler](#web-crawler) |
| [google-maps](#google-maps) | [purple-air](#purple-air) | [web-fetcher](#web-fetcher) |
| [google-search](#google-search) | [satellite-center](#satellite-center) | [wikipedia](#wikipedia) |
| [google-weather](#google-weather) | [socrata-data](#socrata-data) | [wonder](#wonder) |
| [gov-data](#gov-data) | [space-weather](#space-weather) | [world-population](#world-population) |

<a id=air-now></a>

## :arrows_counterclockwise: air-now

Compare current AirNow observations with air quality forecasts for a ZIP code or coordinates. Convert results to rows and summarize them.

[Skill guide](air-now/SKILL.md) · [Tool reference](air-now/references/REFERENCE.md) · [Dependencies](air-now/requirements.txt) · [Back to index](#skill-index)

<a id=arxiv></a>

## :arrows_counterclockwise: arxiv

Search arXiv for scholarly papers. Choose how many documents to return, whether to retrieve full text, and how much metadata to include.

[Skill guide](arxiv/SKILL.md) · [Tool reference](arxiv/references/REFERENCE.md) · [Dependencies](arxiv/requirements.txt) · [Back to index](#skill-index)

<a id=astro-catalog></a>

## :arrows_counterclockwise: astro-catalog

Look up an object by name or search a circular region around sky coordinates. Convert catalog tables into records for analysis.

[Skill guide](astro-catalog/SKILL.md) · [Tool reference](astro-catalog/references/REFERENCE.md) · [Dependencies](astro-catalog/requirements.txt) · [Back to index](#skill-index)

<a id=astro-query></a>

## :arrows_counterclockwise: astro-query

Query SIMBAD for an astronomical object, list its alternate identifiers, or find objects in a region of the sky.

[Skill guide](astro-query/SKILL.md) · [Tool reference](astro-query/references/REFERENCE.md) · [Dependencies](astro-query/requirements.txt) · [Back to index](#skill-index)

<a id=climate-data></a>

## :arrows_counterclockwise: climate-data

Find NCEI climate datasets and retrieve observations for a date range. Combine result pages and summarize the records.

[Skill guide](climate-data/SKILL.md) · [Tool reference](climate-data/references/REFERENCE.md) · [Dependencies](climate-data/requirements.txt) · [Back to index](#skill-index)

<a id=earth-observatory></a>

## :arrows_counterclockwise: earth-observatory

Explore natural events alongside their categories, reporting sources, and available imagery layers.

[Skill guide](earth-observatory/SKILL.md) · [Tool reference](earth-observatory/references/REFERENCE.md) · [Dependencies](earth-observatory/requirements.txt) · [Back to index](#skill-index)

<a id=eo-net></a>

## :arrows_counterclockwise: eo-net

Filter NASA EONET v3 events by date or geographic extent. Convert events and categories into rows for summary reports.

[Skill guide](eo-net/SKILL.md) · [Tool reference](eo-net/references/REFERENCE.md) · [Dependencies](eo-net/requirements.txt) · [Back to index](#skill-index)

<a id=epa-envirofacts></a>

## :arrows_counterclockwise: epa-envirofacts

Query EPA Envirofacts tables and turn the returned environmental records into rows and summaries.

[Skill guide](epa-envirofacts/SKILL.md) · [Tool reference](epa-envirofacts/references/REFERENCE.md) · [Dependencies](epa-envirofacts/requirements.txt) · [Back to index](#skill-index)

<a id=global-health></a>

## :arrows_counterclockwise: global-health

Look up WHO indicator definitions and query the Athena service for global health data.

[Skill guide](global-health/SKILL.md) · [Tool reference](global-health/references/REFERENCE.md) · [Dependencies](global-health/requirements.txt) · [Back to index](#skill-index)

<a id=global-imagery></a>

## :arrows_counterclockwise: global-imagery

Discover map services and request imagery through WMS. Build map URLs or retrieve a map in Mercator projection.

[Skill guide](global-imagery/SKILL.md) · [Tool reference](global-imagery/references/REFERENCE.md) · [Dependencies](global-imagery/requirements.txt) · [Back to index](#skill-index)

<a id=google-drive></a>

## :arrows_counterclockwise: google-drive

Retrieve documents from Google Drive with LangChain. Inspect the supported file types, templates, and retrieval modes.

[Skill guide](google-drive/SKILL.md) · [Tool reference](google-drive/references/REFERENCE.md) · [Dependencies](google-drive/requirements.txt) · [Back to index](#skill-index)

<a id=google-geocoding></a>

## :arrows_counterclockwise: google-geocoding

Find coordinates for an address, reverse geocode a point, or look up a location by Google place ID.

[Skill guide](google-geocoding/SKILL.md) · [Tool reference](google-geocoding/references/REFERENCE.md) · [Dependencies](google-geocoding/requirements.txt) · [Back to index](#skill-index)

<a id=google-maps></a>

## :arrows_counterclockwise: google-maps

Validate postal addresses, convert between addresses and coordinates, and request directions between locations.

[Skill guide](google-maps/SKILL.md) · [Tool reference](google-maps/references/REFERENCE.md) · [Dependencies](google-maps/requirements.txt) · [Back to index](#skill-index)

<a id=google-search></a>

## :arrows_counterclockwise: google-search

Search the web or find images through a configured Google Programmable Search engine.

[Skill guide](google-search/SKILL.md) · [Tool reference](google-search/references/REFERENCE.md) · [Dependencies](google-search/requirements.txt) · [Back to index](#skill-index)

<a id=google-weather></a>

## :arrows_counterclockwise: google-weather

Resolve a location and retrieve current conditions, hourly or daily forecasts, recent hourly observations, and weather alerts.

[Skill guide](google-weather/SKILL.md) · [Tool reference](google-weather/references/REFERENCE.md) · [Dependencies](google-weather/requirements.txt) · [Back to index](#skill-index)

<a id=gov-data></a>

## :arrows_counterclockwise: gov-data

Search GovInfo publications, inspect a publication package, or browse records in a collection.

[Skill guide](gov-data/SKILL.md) · [Tool reference](gov-data/references/REFERENCE.md) · [Dependencies](gov-data/requirements.txt) · [Back to index](#skill-index)

<a id=grokipedia></a>

## :arrows_counterclockwise: grokipedia

Search Grokipedia for matching entries and retrieve a selected page for closer reading.

[Skill guide](grokipedia/SKILL.md) · [Tool reference](grokipedia/references/REFERENCE.md) · [Dependencies](grokipedia/requirements.txt) · [Back to index](#skill-index)

<a id=health-data></a>

## :arrows_counterclockwise: health-data

Inspect a health dataset’s metadata and retrieve rows from a Socrata-compatible public health portal.

[Skill guide](health-data/SKILL.md) · [Tool reference](health-data/references/REFERENCE.md) · [Dependencies](health-data/requirements.txt) · [Back to index](#skill-index)

<a id=historical-weather></a>

## :arrows_counterclockwise: historical-weather

Resolve a place name and retrieve historical weather at daily or hourly intervals.

[Skill guide](historical-weather/SKILL.md) · [Tool reference](historical-weather/references/REFERENCE.md) · [Dependencies](historical-weather/requirements.txt) · [Back to index](#skill-index)

<a id=internet-archive></a>

## :arrows_counterclockwise: internet-archive

Search Internet Archive holdings and narrow the results by collection or media type.

[Skill guide](internet-archive/SKILL.md) · [Tool reference](internet-archive/references/REFERENCE.md) · [Dependencies](internet-archive/requirements.txt) · [Back to index](#skill-index)

<a id=nasa-firms></a>

## :arrows_counterclockwise: nasa-firms

Check sensor data availability and retrieve fire detections for an area. Convert FIRMS CSV results into rows and summaries.

[Skill guide](nasa-firms/SKILL.md) · [Tool reference](nasa-firms/references/REFERENCE.md) · [Dependencies](nasa-firms/requirements.txt) · [Back to index](#skill-index)

<a id=national-map></a>

## :arrows_counterclockwise: national-map

Browse USGS National Map datasets and find downloadable products that cover a geographic bounding box.

[Skill guide](national-map/SKILL.md) · [Tool reference](national-map/references/REFERENCE.md) · [Dependencies](national-map/requirements.txt) · [Back to index](#skill-index)

<a id=naval-observatory></a>

## :arrows_counterclockwise: naval-observatory

Retrieve U.S. Naval Observatory celestial navigation data for a specified observation date, time, and location.

[Skill guide](naval-observatory/SKILL.md) · [Tool reference](naval-observatory/references/REFERENCE.md) · [Dependencies](naval-observatory/requirements.txt) · [Back to index](#skill-index)

<a id=nearby-objects></a>

## :arrows_counterclockwise: nearby-objects

Explore close approaches, small-body records, and fireball reports. Look up potential human exploration targets in NHATS.

[Skill guide](nearby-objects/SKILL.md) · [Tool reference](nearby-objects/references/REFERENCE.md) · [Dependencies](nearby-objects/requirements.txt) · [Back to index](#skill-index)

<a id=open-aq></a>

## :arrows_counterclockwise: open-aq

Find OpenAQ monitoring locations by country, provider, or measured pollutant. Retrieve the latest readings by location or parameter.

[Skill guide](open-aq/SKILL.md) · [Tool reference](open-aq/references/REFERENCE.md) · [Dependencies](open-aq/requirements.txt) · [Back to index](#skill-index)

<a id=open-science></a>

## :arrows_counterclockwise: open-science

Look up a research dataset by accession and retrieve its metadata, assay details, or associated data.

[Skill guide](open-science/SKILL.md) · [Tool reference](open-science/references/REFERENCE.md) · [Dependencies](open-science/requirements.txt) · [Back to index](#skill-index)

<a id=open-sky></a>

## :arrows_counterclockwise: open-sky

Retrieve aircraft positions, flight histories, airport arrivals and departures, or a flight track from OpenSky.

[Skill guide](open-sky/SKILL.md) · [Tool reference](open-sky/references/REFERENCE.md) · [Dependencies](open-sky/requirements.txt) · [Back to index](#skill-index)

<a id=open-weather></a>

## :arrows_counterclockwise: open-weather

Find a location with Open-Meteo and retrieve current conditions or hourly and daily forecasts.

[Skill guide](open-weather/SKILL.md) · [Tool reference](open-weather/references/REFERENCE.md) · [Dependencies](open-weather/requirements.txt) · [Back to index](#skill-index)

<a id=purple-air></a>

## :arrows_counterclockwise: purple-air

Find PurpleAir sensors within a bounding box, select measurement fields, and summarize readings for a sensor or an area.

[Skill guide](purple-air/SKILL.md) · [Tool reference](purple-air/references/REFERENCE.md) · [Dependencies](purple-air/requirements.txt) · [Back to index](#skill-index)

<a id=satellite-center></a>

## :arrows_counterclockwise: satellite-center

List observatories and ground stations and retrieve location data for selected objects.

[Skill guide](satellite-center/SKILL.md) · [Tool reference](satellite-center/references/REFERENCE.md) · [Dependencies](satellite-center/requirements.txt) · [Back to index](#skill-index)

<a id=socrata-data></a>

## :arrows_counterclockwise: socrata-data

Inspect a dataset’s metadata and query rows by portal domain and dataset identifier across Socrata-compatible sites.

[Skill guide](socrata-data/SKILL.md) · [Tool reference](socrata-data/references/REFERENCE.md) · [Dependencies](socrata-data/requirements.txt) · [Back to index](#skill-index)

<a id=space-weather></a>

## :arrows_counterclockwise: space-weather

Retrieve NASA DONKI space weather records for a selected event type and date range.

[Skill guide](space-weather/SKILL.md) · [Tool reference](space-weather/references/REFERENCE.md) · [Dependencies](space-weather/requirements.txt) · [Back to index](#skill-index)

<a id=star-chart></a>

## :arrows_counterclockwise: star-chart

Search for an astronomical object and retrieve a static sky chart by object name or coordinates.

[Skill guide](star-chart/SKILL.md) · [Tool reference](star-chart/references/REFERENCE.md) · [Dependencies](star-chart/requirements.txt) · [Back to index](#skill-index)

<a id=star-map></a>

## :arrows_counterclockwise: star-map

Generate interactive sky map links for an object or sky position and retrieve a snapshot.

[Skill guide](star-map/SKILL.md) · [Tool reference](star-map/references/REFERENCE.md) · [Dependencies](star-map/requirements.txt) · [Back to index](#skill-index)

<a id=the-news></a>

## :arrows_counterclockwise: the-news

Search for news articles using the filters available for the selected news endpoint.

[Skill guide](the-news/SKILL.md) · [Tool reference](the-news/references/REFERENCE.md) · [Dependencies](the-news/requirements.txt) · [Back to index](#skill-index)

<a id=tides-and-currents></a>

## :arrows_counterclockwise: tides-and-currents

Look up a NOAA station and compare observed water levels with predicted tides for a chosen date range and datum.

[Skill guide](tides-and-currents/SKILL.md) · [Tool reference](tides-and-currents/references/REFERENCE.md) · [Dependencies](tides-and-currents/requirements.txt) · [Back to index](#skill-index)

<a id=united-nations></a>

## :arrows_counterclockwise: united-nations

Download UNdata datasets or submit an SDMX query for statistical data.

[Skill guide](united-nations/SKILL.md) · [Tool reference](united-nations/references/REFERENCE.md) · [Dependencies](united-nations/requirements.txt) · [Back to index](#skill-index)

<a id=us-census></a>

## :arrows_counterclockwise: us-census

Inspect Census variable definitions and request tables for selected fields, filters, and geographic areas.

[Skill guide](us-census/SKILL.md) · [Tool reference](us-census/references/REFERENCE.md) · [Dependencies](us-census/requirements.txt) · [Back to index](#skill-index)

<a id=us-congress></a>

## :arrows_counterclockwise: us-congress

Browse Congresses and search bills, laws, and committee reports. Retrieve individual records by their legislative identifiers.

[Skill guide](us-congress/SKILL.md) · [Tool reference](us-congress/references/REFERENCE.md) · [Dependencies](us-congress/requirements.txt) · [Back to index](#skill-index)

<a id=usgs-earthquakes></a>

## :arrows_counterclockwise: usgs-earthquakes

Read USGS earthquake feeds or run a filtered event search. Convert timestamps and summarize earthquake features.

[Skill guide](usgs-earthquakes/SKILL.md) · [Tool reference](usgs-earthquakes/references/REFERENCE.md) · [Dependencies](usgs-earthquakes/requirements.txt) · [Back to index](#skill-index)

<a id=usgs-science-base></a>

## :arrows_counterclockwise: usgs-science-base

Search the USGS ScienceBase catalog or retrieve a single item by ID. Combine pages and summarize item records.

[Skill guide](usgs-science-base/SKILL.md) · [Tool reference](usgs-science-base/references/REFERENCE.md) · [Dependencies](usgs-science-base/requirements.txt) · [Back to index](#skill-index)

<a id=usgs-water-data></a>

## :arrows_counterclockwise: usgs-water-data

Find monitoring sites, inspect time series metadata, and retrieve the latest continuous or daily water measurements.

[Skill guide](usgs-water-data/SKILL.md) · [Tool reference](usgs-water-data/references/REFERENCE.md) · [Dependencies](usgs-water-data/requirements.txt) · [Back to index](#skill-index)

<a id=uv-index></a>

## :arrows_counterclockwise: uv-index

Retrieve hourly or daily EPA UV Index forecasts by ZIP code or by city and state.

[Skill guide](uv-index/SKILL.md) · [Tool reference](uv-index/references/REFERENCE.md) · [Dependencies](uv-index/requirements.txt) · [Back to index](#skill-index)

<a id=web-crawler></a>

## :arrows_counterclockwise: web-crawler

Follow links across multiple pages and collect page content. Use optional Playwright rendering for JavaScript-driven sites.

[Skill guide](web-crawler/SKILL.md) · [Tool reference](web-crawler/references/REFERENCE.md) · [Dependencies](web-crawler/requirements.txt) · [Back to index](#skill-index)

<a id=web-fetcher></a>

## :arrows_counterclockwise: web-fetcher

Fetch a single page and extract text, headings, tables, links, images, or structured data from its HTML.

[Skill guide](web-fetcher/SKILL.md) · [Tool reference](web-fetcher/references/REFERENCE.md) · [Dependencies](web-fetcher/requirements.txt) · [Back to index](#skill-index)

<a id=wikipedia></a>

## :arrows_counterclockwise: wikipedia

Retrieve Wikipedia articles as LangChain documents for a search query.

[Skill guide](wikipedia/SKILL.md) · [Tool reference](wikipedia/references/REFERENCE.md) · [Dependencies](wikipedia/requirements.txt) · [Back to index](#skill-index)

<a id=wonder></a>

## :arrows_counterclockwise: wonder

Build an XML request for a CDC WONDER dataset, retrieve a template, or submit a completed query.

[Skill guide](wonder/SKILL.md) · [Tool reference](wonder/references/REFERENCE.md) · [Dependencies](wonder/requirements.txt) · [Back to index](#skill-index)

<a id=world-population></a>

## :arrows_counterclockwise: world-population

Browse or search the WorldPop catalog and inspect raster metadata before selecting a population dataset.

[Skill guide](world-population/SKILL.md) · [Tool reference](world-population/references/REFERENCE.md) · [Dependencies](world-population/requirements.txt) · [Back to index](#skill-index)

## License

Skittles is available under the [MIT License](LICENSE.txt).
