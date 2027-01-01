# Available skills

Skittles provides 54 standalone skill bundles. Each entry links to its `SKILL.md`, which defines when to use it, its workflow, constraints, and any bundled scripts or dependencies. Not every bundle includes executable code.

| Skill | Purpose |
| --- | --- |
| [air-now](../air-now/SKILL.md) | Compare current AirNow observations with air quality forecasts for a ZIP code or coordinates. Convert results to rows and summarize them. |
| [arxiv](../arxiv/SKILL.md) | Search arXiv for scholarly papers. Choose how many documents to return, whether to retrieve full text, and how much metadata to include. |
| [astro-catalog](../astro-catalog/SKILL.md) | Look up an object by name or search a circular region around sky coordinates. Convert catalog tables into records for analysis. |
| [astro-query](../astro-query/SKILL.md) | Query SIMBAD for an astronomical object, list its alternate identifiers, or find objects in a region of the sky. |
| [climate-data](../climate-data/SKILL.md) | Find NCEI climate datasets and retrieve observations for a date range. Combine result pages and summarize the records. |
| [earth-observatory](../earth-observatory/SKILL.md) | Explore natural events alongside their categories, reporting sources, and available imagery layers. |
| [eo-net](../eo-net/SKILL.md) | Filter NASA EONET v3 events by date or geographic extent. Convert events and categories into rows for summary reports. |
| [epa-envirofacts](../epa-envirofacts/SKILL.md) | Query EPA Envirofacts tables and turn the returned environmental records into rows and summaries. |
| [global-health](../global-health/SKILL.md) | Look up WHO indicator definitions and query the Athena service for global health data. |
| [global-imagery](../global-imagery/SKILL.md) | Discover map services and request imagery through WMS. Build map URLs or retrieve a map in Mercator projection. |
| [google-drive](../google-drive/SKILL.md) | Retrieve documents from Google Drive with LangChain. Inspect the supported file types, templates, and retrieval modes. |
| [google-geocoding](../google-geocoding/SKILL.md) | Find coordinates for an address, reverse geocode a point, or look up a location by Google place ID. |
| [google-maps](../google-maps/SKILL.md) | Validate postal addresses, convert between addresses and coordinates, and request directions between locations. |
| [google-search](../google-search/SKILL.md) | Search the web or find images through a configured Google Programmable Search engine. |
| [google-weather](../google-weather/SKILL.md) | Resolve a location and retrieve current conditions, hourly or daily forecasts, recent hourly observations, and weather alerts. |
| [gov-data](../gov-data/SKILL.md) | Search GovInfo publications, inspect a publication package, or browse records in a collection. |
| [grokipedia](../grokipedia/SKILL.md) | Search Grokipedia for matching entries and retrieve a selected page for closer reading. |
| [health-data](../health-data/SKILL.md) | Inspect a health dataset’s metadata and retrieve rows from a Socrata-compatible public health portal. |
| [historical-weather](../historical-weather/SKILL.md) | Resolve a place name and retrieve historical weather at daily or hourly intervals. |
| [internet-archive](../internet-archive/SKILL.md) | Search Internet Archive holdings and narrow the results by collection or media type. |
| [nasa-firms](../nasa-firms/SKILL.md) | Check sensor data availability and retrieve fire detections for an area. Convert FIRMS CSV results into rows and summaries. |
| [national-map](../national-map/SKILL.md) | Browse USGS National Map datasets and find downloadable products that cover a geographic bounding box. |
| [naval-observatory](../naval-observatory/SKILL.md) | Retrieve U.S. Naval Observatory celestial navigation data for a specified observation date, time, and location. |
| [nearby-objects](../nearby-objects/SKILL.md) | Explore close approaches, small-body records, and fireball reports. Look up potential human exploration targets in NHATS. |
| [on-board](../on-board/SKILL.md) | Equip applications with customized web search, file search, image generation, code execution, browser control, and shell tools. Import the shared implementations or expose selected tools through OpenAI, Grok, Claude, and Gemini adapters. Hosted backends use OpenAI; browser and subprocess operations run locally. |
| [open-aq](../open-aq/SKILL.md) | Find OpenAQ monitoring locations by country, provider, or measured pollutant. Retrieve the latest readings by location or parameter. |
| [open-science](../open-science/SKILL.md) | Look up a research dataset by accession and retrieve its metadata, assay details, or associated data. |
| [open-sky](../open-sky/SKILL.md) | Retrieve aircraft positions, flight histories, airport arrivals and departures, or a flight track from OpenSky. |
| [open-weather](../open-weather/SKILL.md) | Find a location with Open-Meteo and retrieve current conditions or hourly and daily forecasts. |
| [purple-air](../purple-air/SKILL.md) | Find PurpleAir sensors within a bounding box, select measurement fields, and summarize readings for a sensor or an area. |
| [satellite-center](../satellite-center/SKILL.md) | List observatories and ground stations and retrieve location data for selected objects. |
| [socrata-data](../socrata-data/SKILL.md) | Inspect a dataset’s metadata and query rows by portal domain and dataset identifier across Socrata-compatible sites. |
| [space-weather](../space-weather/SKILL.md) | Retrieve NASA DONKI space weather records for a selected event type and date range. |
| [star-chart](../star-chart/SKILL.md) | Search for an astronomical object and retrieve a static sky chart by object name or coordinates. |
| [star-map](../star-map/SKILL.md) | Generate interactive sky map links for an object or sky position and retrieve a snapshot. |
| [the-news](../the-news/SKILL.md) | Search for news articles using the filters available for the selected news endpoint. |
| [tides-and-currents](../tides-and-currents/SKILL.md) | Look up a NOAA station and compare observed water levels with predicted tides for a chosen date range and datum. |
| [united-nations](../united-nations/SKILL.md) | Download UNdata datasets or submit an SDMX query for statistical data. |
| [us-census](../us-census/SKILL.md) | Inspect Census variable definitions and request tables for selected fields, filters, and geographic areas. |
| [us-congress](../us-congress/SKILL.md) | Browse Congresses and search bills, laws, and committee reports. Retrieve individual records by their legislative identifiers. |
| [usgs-earthquakes](../usgs-earthquakes/SKILL.md) | Read USGS earthquake feeds or run a filtered event search. Convert timestamps and summarize earthquake features. |
| [usgs-science-base](../usgs-science-base/SKILL.md) | Search the USGS ScienceBase catalog or retrieve a single item by ID. Combine pages and summarize item records. |
| [usgs-water-data](../usgs-water-data/SKILL.md) | Find monitoring sites, inspect time series metadata, and retrieve the latest continuous or daily water measurements. |
| [uv-index](../uv-index/SKILL.md) | Retrieve hourly or daily EPA UV Index forecasts by ZIP code or by city and state. |
| [web-crawler](../web-crawler/SKILL.md) | Follow links across multiple pages and collect page content. Use optional Playwright rendering for JavaScript-driven sites. |
| [web-fetcher](../web-fetcher/SKILL.md) | Fetch a single page and extract text, headings, tables, links, images, or structured data from its HTML. |
| [wikipedia](../wikipedia/SKILL.md) | Retrieve Wikipedia articles as LangChain documents for a search query. |
| [wonder](../wonder/SKILL.md) | Build an XML request for a CDC WONDER dataset, retrieve a template, or submit a completed query. |
| [world-population](../world-population/SKILL.md) | Browse or search the WorldPop catalog and inspect raster metadata before selecting a population dataset. |
| [citation-verify](../citation-verify/SKILL.md) | Verify bibliographic metadata and assess whether cited sources support specific claims. The guide uses a manual-first evidence protocol; no CLI package is bundled. |
| [docx](../docx/SKILL.md) | Create, read, and edit Word documents with docx-js, Pandoc, OOXML guidance, and native Word workflows for comments and tracked changes. |
| [pptx](../pptx/SKILL.md) | Create and inspect PowerPoint decks with pptxgenjs, markitdown, native PowerPoint or Impress editing, and rendered visual review. |
| [statistical-analysis](../statistical-analysis/SKILL.md) | Choose and report statistical analyses with assumption checks, effect sizes, power analysis, and Bayesian alternatives. Dependencies are listed in the bundle. |
| [xlsx](../xlsx/SKILL.md) | Create, inspect, and edit spreadsheets with openpyxl and pandas; recalculate in Excel or LibreOffice and review cached formula results. |

For installation and configuration, see the [README](../README.md).