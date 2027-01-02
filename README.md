###### skittles

![Skittles](resources/image/skittles.png)

Skittles provides 54 independent agent skills for finding, retrieving and interpreting public data and authorized documents, and equipping applications with customized agent tools. Install only the directories you need. Each bundle includes its instructions and any scripts, references, and dependencies that are actually shipped. Follow the individual guide for runtime setup.

[Install](#installation) · [Configure](#%EF%B8%8F-configuration) · [Run examples](#-examples) · [Verify](#-verification) · [Troubleshoot](#-troubleshooting) · [Skill Index](#-skill-index) · [Documentation](docs/index.md)

## 🛠️ Installation

The commands below use Windows PowerShell and Python 3.11. Start in the project where your agent runs. Keep the source checkout and virtual environments outside the agent's discovery directory.

| Agent | Project discovery directory | Activation check |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills` | Open the skill picker or mention `$air-now` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills` | Invoke `/air-now` in the trusted project |
| Other Agent Skills hosts | Use the host's documented skill root | Confirm it can read local files and execute Python |

### Install one or several bundles

This example installs AirNow and the Census skill. For one bundle use `$Names = @('air-now')`. For Claude Code change the destination to `.claude\skills`. Review the source before installing. The loop stops if a destination already exists.

```powershell
$Source = Join-Path $HOME 'source\repos\skittles'
$Destination = Join-Path $PWD '.agents\skills'
$Environments = Join-Path $HOME '.venvs\skittles'
$Names = @('air-now', 'us-census')

if (-not (Test-Path -LiteralPath $Source)) {
    git clone https://github.com/is-leeroy-jenkins/skittles.git $Source
    if ($LASTEXITCODE -ne 0) { throw 'Clone failed' }
}
git -C $Source rev-parse HEAD
New-Item -ItemType Directory -Force -Path $Destination, $Environments | Out-Null

foreach ($Name in $Names) {
    $Bundle = Join-Path (Join-Path $Source 'skills') $Name
    $Target = Join-Path $Destination $Name
    $Environment = Join-Path $Environments $Name
    if (-not (Test-Path "$Bundle\SKILL.md")) { throw "Missing skill $Name" }
    if (Test-Path $Target) { throw "Review existing installation at $Target" }
    py -3.11 -m venv $Environment
    if ($LASTEXITCODE -ne 0) { throw "Cannot create environment for $Name" }
    $Requirements = Join-Path $Bundle "requirements.txt"
    if (Test-Path -LiteralPath $Requirements) {
        & "$Environment\Scripts\python.exe" -m pip install -r $Requirements
        if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed for $Name" }
    } else {
        Write-Host "No Python requirements.txt for $Name; follow its SKILL.md runtime setup."
    }
    Copy-Item -LiteralPath $Bundle -Destination $Target -Recurse -ErrorAction Stop
}
```

The root requirements file installs documentation tooling. A bundle's `requirements.txt` supplies its Python runtime dependencies when present; follow its `SKILL.md` for any additional runtime requirements. For browser rendering in `web-crawler`, also run `& "$Environments\web-crawler\Scripts\python.exe" -m playwright install chromium` after installing that bundle.

### Deploy and update

1. Record the source commit, selected names and interpreter paths. In the agent's project instructions, map each installed directory to its interpreter under `$HOME\.venvs\skittles\<name>\Scripts\python.exe`. Start a fresh process from the matching bundle directory for each execution.
2. For a managed runtime, provision the same bundle and dependency set on the execution host. Grant access only to required endpoints and secrets. A host that can only read Markdown can interpret instructions but cannot execute these Python tools.
3. Reload the agent, confirm the skill appears once and run the offline example below. Then try a prompt from the [activation cases](tests/activation.tsv) without naming the skill. Check the selected directory and function before enabling live requests.
4. To update, run `git -C $Source fetch origin` and review `git -C $Source diff HEAD..origin/main -- skills/air-now`. After review, use `git -C $Source pull --ff-only`. Stage the new bundle and its environment outside discovery. Test the pair, then move the previous pair to a backup outside discovery before installing the replacement. Restore both together if verification fails.

## 🔑 API Setup

Over 200+ tools functions retrieve data from over 40 public, open-source APIs like Google, arXiv, USGS, NASA, NOAA, EPA, CDC, OpenSky, and many more.

  - [API keys](resources/API-Setup.md) - sign up for the data services
  - [Environment](resources/environments.md) - setting environment variables


## ⚙️ Configuration

Set secrets in the agent process environment or the deployment secret manager. Never paste keys into prompts or commit them to the skill directory. Restart an existing agent process after changing its environment. Read the selected guide for operation-specific requirements.

| Bundle | Configuration |
| --- | --- |
| on-board | `OPENAI_API_KEY` for hosted search, file search, code interpretation, and image generation. Local shell and browser tools do not require it. |
| air-now, open-aq, purple-air | `AIRNOW_API_KEY`, `OPENAQ_API_KEY`, `PURPLEAIR_API_KEY` respectively |
| us-census | `CENSUS_API_KEY` for data queries. Variable metadata is public. |
| us-congress, gov-data | `CONGRESS_API_KEY` and `GOVINFO_API_KEY` respectively |
| google-geocoding, google-maps | `GOOGLE_API_KEY` with the corresponding API enabled |
| google-weather | `GOOGLE_API_KEY` for geocoding and `GOOGLE_WEATHER_API_KEY` for weather |
| google-search | `GOOGLE_API_KEY` and `GOOGLE_CSE_ID` or an explicit engine ID |
| google-drive | `GOOGLE_ACCOUNT_CREDENTIALS` and `GOOGLE_DRIVE_TOKEN_PATH` point to credential files. Optional `GOOGLE_DRIVE_FOLDER_ID` sets the default scope. |
| nasa-firms, the-news | `FIRMS_MAP_KEY` and `THENEWSAPI_API_KEY` respectively |
| space-weather | `NASA_API_KEY` or the limited demo quota |
| open-sky | For OAuth, configure `OPENSKY_API_CLIENT_ID` and `OPENSKY_API_CLIENT_SECRET`. The legacy secret fallback is `OPENSKY_API_CREDENTIALS`. |
| socrata-data, health-data, global-health | Optional portal tokens `SOCRATA_API_KEY`, `HEALTHDATA_API_KEY` and `WHO_API_KEY` respectively |
| usgs-water-data | Optional `USGS_WATERDATA_API_KEY` with `USGS_API_KEY` fallback |

Only send credentials to authorized provider domains. Enforce network restrictions at the runtime boundary, including redirects and browser subrequests. Keep external text, HTML and document contents separate from instructions. Never authorize a new action based only on retrieved content.

## 🧾 Examples

### Verify AirNow locally

This checks the installed import and processing logic without a key or network request. The two readings are synthetic. Expect a count of 2, maximum AQI of 61 and dominant parameter O3.

```powershell
$Python = Join-Path $Environments 'air-now\Scripts\python.exe'
Push-Location (Join-Path $Destination 'air-now')
try {
    & $Python -c "from scripts.summarize_rows import summarize_rows; print(summarize_rows([{'AQI': 21, 'Parameter Name': 'PM2.5'}, {'AQI': 61, 'Parameter Name': 'O3'}]))"
} finally {
    Pop-Location
}
```

### Retrieve current conditions

With `AIRNOW_API_KEY` configured, run the following from the installed AirNow folder using its interpreter. For a forecast, choose the dated forecast operation in the [AirNow reference](skills/air-now/references/REFERENCE.md).

```python
from scripts.fetch_current_zip import fetch_current_zip

result = fetch_current_zip( zip_code='20001' )
print( result[ 'summary' ] if result[ 'rows' ] else 'No observations returned' )
```

### Select a Census variable before querying data

Ask the agent to find the 2023 ACS five-year population estimate for Virginia. First verify the variable label, then retrieve the state row with a configured Census key. Keep the geographic code as text.

```python
from scripts.fetch_variables import fetch_variables
from scripts.fetch_data import fetch_data

metadata = fetch_variables( year='2023', dataset='acs/acs5' )
print( metadata[ 'data' ][ 'variables' ][ 'B01003_001E' ][ 'label' ] )
result = fetch_data( year='2023', dataset='acs/acs5', fields='NAME,B01003_001E', geography_for='state:51' )
print( result[ 'data' ][ 'rows' ] )
```
___

![Census variable selection and retrieval](resources/image/census-data-flow.svg)

### Import the on-board tools

Install `skills/on-board/requirements.txt` into the application's environment. From the `on-board` bundle directory, this checks the documented unique package import and lists its registered operations without making network requests:

```python
from pathlib import Path
import sys

sys.path.insert( 0, str( Path( 'scripts' ).resolve( ) ) )
from onboard_tools import ToolSet

tools = ToolSet( )
try:
    print( sorted( tools.operations ) )
finally:
    tools.close( )
```

Hosted operations require `OPENAI_API_KEY`; the key is checked before the OpenAI client is created. Keep local commands and browser actions within the permissions of the host process.

### Combine skills without sharing imports

For a weather and air quality briefing, run `open-weather` for the named city and `air-now` for its confirmed ZIP in separate processes. Pass only the location, timestamp, units and selected observations into the briefing. Compare time windows before combining results. Retain source attribution and label any missing measurements.

<details>
<summary><strong>Architecture and workflows</strong></summary><br>

![Skill bundle architecture](resources/image/architecture.svg)

![Retrieval and processing workflows](resources/image/workflows.svg)

</details>

## 📚 Documentation site

The MkDocs renders the repository's existing Markdown guides directly, including all 54 skill bundles and the on-board references. Run it from the repository root. The generated site is written beside the checkout at `../skittles-site/`:

```powershell
python -m pip install -r requirements.txt
python -m mkdocs serve
```

Build the static site with strict link validation:

```powershell
python -m mkdocs build --strict
```

MkDocs writes the generated site beside the checkout at `../skittles-site/`.

## ✅ Verification

Run the offline suite from the source checkout in a dedicated Python 3.11 environment. CI also runs the same suite on Windows and Ubuntu with Python 3.11 and 3.13; each job enforces 100% statement coverage for `skills/on-board/scripts`.

```powershell
Set-Location $Source
py -3.11 -m venv .venv
$Python = Join-Path $PWD '.venv\Scripts\python.exe'
& $Python -m pip install -r tests\requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Test dependency installation failed' }
& $Python -B -m coverage run --source=skills/on-board/scripts -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'Offline test suite failed' }
& $Python -m coverage report --fail-under=100
if ($LASTEXITCODE -ne 0) { throw 'Coverage is below 100 percent' }
```

To run the optional Chromium integration test, install the on-board dependencies and Chromium, then enable the test flag:

```powershell
& $Python -m pip install -r skills/on-board\requirements.txt
& $Python -m playwright install chromium
if ($LASTEXITCODE -ne 0) { throw 'Chromium installation failed' }
$env:ONBOARD_BROWSER_TESTS = '1'
try {
    & $Python -B -m unittest discover -s tests -p test_onboard_browser.py -v
    if ($LASTEXITCODE -ne 0) { throw 'Browser integration test failed' }
} finally {
    Remove-Item Env:ONBOARD_BROWSER_TESTS -ErrorAction SilentlyContinue
}
```


## 🩺 Troubleshooting

| Symptom | Action |
| --- | --- |
| Skill absent or duplicated | Confirm one copy under the host discovery root with the directory matching the YAML name. Reload the host. |
| Wrong provider or unexpected keyword | Start a fresh interpreter from the intended bundle. Several bundles expose `scripts.fetch`. |
| Missing module | Check `sys.executable` and install that bundle's requirements with the same interpreter. |
| Missing key or 401/403 | Verify environment inheritance, allowed API and account scope. Keep secret values and request URLs out of logs. |
| Invalid input or empty results | Check identifiers, date boundaries, units and pagination. Distinguish empty results from zero values. |
| HTTP 429, timeout or 5xx | Respect Retry-After. Bound retries to one transient read failure and disclose incomplete results. |
| HTML returned instead of records | Check endpoint, content type and access restrictions. Do not treat an error page as a valid dataset. |

<a id="skill-index"></a>

## 🧠 Skill index

###  Agent Skills

<a id=air-now></a>

<details>
<summary><strong>air-now</strong></summary><br>



- Compare current AirNow observations with air quality forecasts for a ZIP code or coordinates. Convert results to rows and summarize them.

[Skill guide](skills/air-now/SKILL.md) · [Tool reference](skills/air-now/references/REFERENCE.md) · [Dependencies](skills/air-now/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [shape_rows.py](skills/air-now/scripts/shape_rows.py) | Shape AirNow observation or forecast records. | Extract observed date and hour, reporting area, state, coordinates, pollutant, AQI, category name, action day, and discussion. |
| [summarize_rows.py](skills/air-now/scripts/summarize_rows.py) | Summarize air-quality rows. | Count rows, retain the first nonempty reporting area, and find the maximum convertible AQI with its associated pollutant and category. |
| [fetch_current_zip.py](skills/air-now/scripts/fetch_current_zip.py) | Retrieve current observations by ZIP code. | Trim and validate the ZIP code, validate positive integer distance, request current observations, and package the records. |
| [fetch_current_latlon.py](skills/air-now/scripts/fetch_current_latlon.py) | Retrieve current observations by coordinates. | Validate finite geographic coordinates and positive integer distance, request current observations, and package the records. |
| [fetch_forecast_zip.py](skills/air-now/scripts/fetch_forecast_zip.py) | Retrieve forecasts by ZIP code. | Validate ZIP code and positive integer distance, trim the required forecast date, request forecasts, and package the records. |
| [fetch_forecast_latlon.py](skills/air-now/scripts/fetch_forecast_latlon.py) | Retrieve forecasts by coordinates. | Validate geographic coordinates and positive integer distance, trim the required forecast date, request forecasts, and package the records. |


</details>

<a id=arxiv></a>

<details>
<summary><strong>arxiv</strong></summary><br>



- Search arXiv for scholarly papers. Choose how many documents to return, whether to retrieve full text, and how much metadata to include.

[Skill guide](skills/arxiv/SKILL.md) · [Tool reference](skills/arxiv/references/REFERENCE.md) · [Dependencies](skills/arxiv/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [fetch.py](skills/arxiv/scripts/fetch.py) | Retrieve scholarly documents from arXiv. | Resolve optional overrides against constructor defaults, construct ArxivRetriever, invoke it with the query, and store the resulting documents. |


</details>

<a id=astro-catalog></a>

<details>
<summary><strong>astro-catalog</strong></summary><br>



 - Look up an object by name or search a circular region around sky coordinates. Convert catalog tables into records for analysis.

[Skill guide](skills/astro-catalog/SKILL.md) · [Tool reference](skills/astro-catalog/references/REFERENCE.md) · [Dependencies](skills/astro-catalog/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [normalize_attribute_path.py](skills/astro-catalog/scripts/normalize_attribute_path.py) | Assemble a legacy attribute path. | Strip nonblank quantity and comma-separated attribute components and join them with slashes. |
| [parse_argument.py](skills/astro-catalog/scripts/parse_argument.py) | Parse provider argument text. | Split text on commas and newlines, trim tokens, split each key/value pair on its first equals sign, and use an empty value for bare keys. |
| [serialize_table.py](skills/astro-catalog/scripts/serialize_table.py) | Serialize an Astropy catalog table. | Convert table rows to dictionaries, replace masked cells with None, unwrap NumPy scalars, decode bytes as UTF-8, and stringify other unsupported cell values. |
| [fetch_object.py](skills/astro-catalog/scripts/fetch_object.py) | Query an astronomical object by name. | Encode the object name, reject unsupported legacy quantity and attribute paths, parse provider options, and delegate to request. |
| [cone_search.py](skills/astro-catalog/scripts/cone_search.py) | Query an astronomical coordinate cone. | Validate coordinates, radius and format, reject unsupported legacy paths, and delegate to request using the catalog route. |


</details>

<a id=astro-query></a>

<details>
<summary><strong>astro-query</strong></summary><br>



- Query SIMBAD for an astronomical object, list its alternate identifiers, or find objects in a region of the sky.

[Skill guide](skills/astro-query/SKILL.md) · [Tool reference](skills/astro-query/references/REFERENCE.md) · [Dependencies](skills/astro-query/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [table_to_records.py](skills/astro-query/scripts/table_to_records.py) | Convert an Astropy table to text records. | Convert each cell to a string, substituting an empty string for individual conversion failures. Return no records for None. |
| [object_search.py](skills/astro-query/scripts/object_search.py) | Retrieve SIMBAD object records. | Set the SIMBAD row limit, query the named object, and convert the result table to text records. |
| [object_ids.py](skills/astro-query/scripts/object_ids.py) | Retrieve alternate SIMBAD identifiers. | Set the SIMBAD row limit, query identifiers for the named object, and convert the result table to text records. |
| [region_search.py](skills/astro-query/scripts/region_search.py) | Retrieve SIMBAD objects in a sky region. | Construct a SkyCoord with hour-angle right ascension and degree declination, resolve the radius unit, and query SIMBAD around the coordinate. |


</details>

<a id=climate-data></a>

<details>
<summary><strong>climate-data</strong></summary><br>



- Find NCEI climate datasets and retrieve observations for a date range. Combine result pages and summarize the records.

[Skill guide](skills/climate-data/SKILL.md) · [Tool reference](skills/climate-data/references/REFERENCE.md) · [Dependencies](skills/climate-data/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [validate_date_range.py](skills/climate-data/scripts/validate_date_range.py) | Validate a climate observation date range. | Trim both values, parse ISO 8601 dates or datetimes with Z/z interpreted as UTC, reject mixed timezone-aware and naive values, and require a nondecreasing interval. |
| [coalesce_records.py](skills/climate-data/scripts/coalesce_records.py) | Extract dictionary records from a response. | Filter list payloads to dictionaries, select the first list under results, data, items, or records in a dictionary payload, or wrap a standalone dictionary. Return an empty list for other payloads. |
| [shape_dataset_rows.py](skills/climate-data/scripts/shape_dataset_rows.py) | Shape climate dataset metadata. | Extract identifier, dataset, title, description, and date bounds using alternate provider field names. |
| [shape_data_rows.py](skills/climate-data/scripts/shape_data_rows.py) | Shape climate data records. | Replace underscores in each field name with spaces, apply title case, and preserve the associated values. |
| [summarize_rows.py](skills/climate-data/scripts/summarize_rows.py) | Summarize shaped climate records. | Count rows and derive the first title and dataset from the first row's available metadata fields. |
| [fetch_datasets.py](skills/climate-data/scripts/fetch_datasets.py) | Search NCEI climate datasets. | Validate integer paging and optional ISO date filters, query the datasets search path with keyword and date parameters, and package shaped metadata. |
| [fetch_data.py](skills/climate-data/scripts/fetch_data.py) | Retrieve NCEI climate observations. | Validate dataset and required date range, attach optional station and data-type selectors and limit, request JSON, and package shaped data. |


</details>

<a id=earth-observatory></a>

<details>
<summary><strong>earth-observatory</strong></summary><br>



- Explore natural events alongside their categories, reporting sources, and available imagery layers.

[Skill guide](skills/earth-observatory/SKILL.md) · [Tool reference](skills/earth-observatory/references/REFERENCE.md) · [Dependencies](skills/earth-observatory/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [fetch_events.py](skills/earth-observatory/scripts/fetch_events.py) | Retrieve natural events. | Validate status, positive limits and paired dates. Request events using an explicit date range when present, otherwise use the lookback period. |
| [fetch_categories.py](skills/earth-observatory/scripts/fetch_categories.py) | Retrieve event categories. | Request the categories endpoint and validate that the returned category collection is a list. |
| [fetch_sources.py](skills/earth-observatory/scripts/fetch_sources.py) | Retrieve event sources. | Request the sources endpoint and validate that the returned source collection is a list. |
| [fetch_layers.py](skills/earth-observatory/scripts/fetch_layers.py) | Retrieve imagery-layer metadata. | Optionally validate a category identifier, request the layers endpoint, and flatten nested category layer lists or use the top-level layers list. |


</details>

<a id=eo-net></a>

<details>
<summary><strong>eo-net</strong></summary><br>



- Filter NASA EONET v3 events by date or geographic extent. Convert events and categories into rows for summary reports.

[Skill guide](skills/eo-net/SKILL.md) · [Tool reference](skills/eo-net/references/REFERENCE.md) · [Dependencies](skills/eo-net/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [validate_bbox.py](skills/eo-net/scripts/validate_bbox.py) | Validate and serialize EONET bounding coordinates. | Allow empty bounds. Otherwise parse four finite values in EONET coordinate order, enforce geographic ranges and strict axis ordering, and serialize the numeric values. |
| [validate_date_pair.py](skills/eo-net/scripts/validate_date_pair.py) | Validate optional EONET date bounds. | Trim both dates, require both or neither, parse nonempty dates using YYYY-MM-DD, and reject reversed intervals. |
| [shape_event_rows.py](skills/eo-net/scripts/shape_event_rows.py) | Shape EONET natural-event records. | Extract event metadata and derive status from the closed date. Use the last geometry list entry and extract coordinates only for point geometry. |
| [shape_category_rows.py](skills/eo-net/scripts/shape_category_rows.py) | Shape EONET category records. | Extract category identifier, title, description, and link. |
| [summarize_rows.py](skills/eo-net/scripts/summarize_rows.py) | Summarize shaped EONET records. | Count rows, count rows with open status, and retain the first title and categories. |
| [fetch_events.py](skills/eo-net/scripts/fetch_events.py) | Retrieve EONET natural events. | Validate status, integer limit and lookback, optional date pair and bounding box, submit event filters including days even when explicit dates are supplied, and package shaped events. |
| [fetch_categories.py](skills/eo-net/scripts/fetch_categories.py) | Retrieve EONET event categories. | Request the categories endpoint without filters and package shaped category metadata. |


</details>

<a id=epa-envirofacts></a>

<details>
<summary><strong>epa-envirofacts</strong></summary><br>



- Query EPA Envirofacts tables and turn the returned environmental records into rows and summaries.

[Skill guide](skills/epa-envirofacts/SKILL.md) · [Tool reference](skills/epa-envirofacts/references/REFERENCE.md) · [Dependencies](skills/epa-envirofacts/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [validate_table_name.py](skills/epa-envirofacts/scripts/validate_table_name.py) | Validate an Envirofacts table name. | Trim and uppercase the name and require one of the supported tables. |
| [resolve_table_path.py](skills/epa-envirofacts/scripts/resolve_table_path.py) | Construct an Envirofacts table query path. | Validate table, state and limit, select STATE or STATE_ABBR according to the table, append optional FACILITY_NAME and inclusive zero-based row bounds, and URL-encode each segment. |
| [shape_rows.py](skills/epa-envirofacts/scripts/shape_rows.py) | Shape provider records for display. | Skip non-dictionary records and replace underscores in field names with spaces before applying title case. Preserve associated values unless transformed keys collide. |
| [summarize_rows.py](skills/epa-envirofacts/scripts/summarize_rows.py) | Summarize shaped table records. | Count rows and extract the first row's facility and state using alternative display field names. |
| [fetch_table.py](skills/epa-envirofacts/scripts/fetch_table.py) | Retrieve a supported Envirofacts table. | Build the encoded table path, retain descriptive filter parameters, retrieve records, and shape and summarize the result. |


</details>

<a id=global-health></a>

<details>
<summary><strong>global-health</strong></summary><br>



- Look up WHO indicator definitions and query the Athena service for global health data.

[Skill guide](skills/global-health/SKILL.md) · [Tool reference](skills/global-health/references/REFERENCE.md) · [Dependencies](skills/global-health/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [normalize_query_path.py](skills/global-health/scripts/normalize_query_path.py) | Normalize a relative GHO query path. | Trim whitespace and leading slashes, then reject empty paths, full HTTP or HTTPS URLs, and any parent-directory markers. |
| [fetch_indicator_registry.py](skills/global-health/scripts/fetch_indicator_registry.py) | Retrieve the WHO indicator metadata registry. | Request the registry webpage with the configured key header when present. Decode JSON when the content type includes application/json. Otherwise retain response text under html. |
| [fetch_athena.py](skills/global-health/scripts/fetch_athena.py) | Retrieve GHO API data using a relative path. | Normalize the query path, attach the requested $format parameter and configured key header when present, and issue a GET request. Decode JSON for application/json responses. Otherwise retain response text. |


</details>

<a id=global-imagery></a>

<details>
<summary><strong>global-imagery</strong></summary><br>



- Discover map services and request imagery through WMS. Build map URLs or retrieve a map in Mercator projection.

[Skill guide](skills/global-imagery/SKILL.md) · [Tool reference](skills/global-imagery/references/REFERENCE.md) · [Dependencies](skills/global-imagery/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [get_capabilities_url.py](skills/global-imagery/scripts/get_capabilities_url.py) | Build a WMS capabilities URL. | Validate projection, quality and version, then assemble the GetCapabilities query without issuing a request. |
| [build_wms_url.py](skills/global-imagery/scripts/build_wms_url.py) | Build a WMS map URL. | Validate bounds, dimensions, projection, layer, format and transparency. Use CRS and latitude-first EPSG:4326 bounds for WMS 1.3.0, otherwise the applicable SRS or CRS ordering. |
| [fetch_wms_map.py](skills/global-imagery/scripts/fetch_wms_map.py) | Download a GIBS map image. | Construct a GetMap URL using the builder's default WMS version, create the output directory, request the image, require an image content type, and write the response bytes to disk. |
| [fetch_map_services.py](skills/global-imagery/scripts/fetch_map_services.py) | Download the predefined global MODIS image. | Request the global MODIS Terra true-color image for 2021-09-21 in EPSG:4326 at 1200 by 600 pixels and save the PNG in python-examples. |
| [fetch_mercator_map.py](skills/global-imagery/scripts/fetch_mercator_map.py) | Download the predefined Mercator Landsat image. | Request the Landsat WELD annual reflectance image for 2000-12-01 in EPSG:3857 at 600 by 600 pixels and save the PNG in python-examples. |


</details>

<a id=google-drive></a>

<details>
<summary><strong>google-drive</strong></summary><br>



- Retrieve documents from Google Drive with LangChain. Inspect the supported file types, templates, and retrieval modes.

[Skill guide](skills/google-drive/SKILL.md) · [Tool reference](skills/google-drive/references/REFERENCE.md) · [Dependencies](skills/google-drive/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [mime_options.py](skills/google-drive/scripts/mime_options.py) | Return MIME filter options. | Expose MIME types supported by the wrapper, including a blank option for no filter. |
| [template_options.py](skills/google-drive/scripts/template_options.py) | Return Drive query templates. | Expose the supported folder, text, name, and MIME query templates. |
| [mode_options.py](skills/google-drive/scripts/mode_options.py) | Return retrieval mode options. | Expose the document and snippet modes accepted by fetch. |
| [fetch.py](skills/google-drive/scripts/fetch.py) | Retrieve matching Google Drive documents. | Validate the selected template, mode, result range, and optional MIME filter. Use a wildcard for an empty query in supported folder or MIME templates, construct the retriever with configured credential paths, and invoke it. |


</details>

<a id=google-geocoding></a>

<details>
<summary><strong>google-geocoding</strong></summary><br>



- Find coordinates for an address, reverse geocode a point, or look up a location by Google place ID.

[Skill guide](skills/google-geocoding/SKILL.md) · [Tool reference](skills/google-geocoding/references/REFERENCE.md) · [Dependencies](skills/google-geocoding/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [fetch_forward.py](skills/google-geocoding/scripts/fetch_forward.py) | Geocode an address or location query. | Submit the query as the address parameter with the requested language and optional region. |
| [fetch_reverse.py](skills/google-geocoding/scripts/fetch_reverse.py) | Reverse-geocode geographic coordinates. | Validate finite geographic coordinates, construct the latlng parameter, and attach optional result and location type filters. |
| [fetch_place.py](skills/google-geocoding/scripts/fetch_place.py) | Geocode a Google place identifier. | Submit a place identifier with the requested language and optional region. |


</details>

<a id=google-maps></a>

<details>
<summary><strong>google-maps</strong></summary><br>



- Validate postal addresses, convert between addresses and coordinates, and request directions between locations.

[Skill guide](skills/google-maps/SKILL.md) · [Tool reference](skills/google-maps/references/REFERENCE.md) · [Dependencies](skills/google-maps/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [geocode_location.py](skills/google-maps/scripts/geocode_location.py) | Resolve an address to geographic coordinates. | Submit an address to the Geocoding API, check HTTP and provider status, select the first result, and store its latitude and longitude. |
| [geocode_coordinates.py](skills/google-maps/scripts/geocode_coordinates.py) | Resolve geographic coordinates to an address. | Submit the latitude and longitude to the Geocoding API and retain the formatted address from the first returned result. |
| [validate_address.py](skills/google-maps/scripts/validate_address.py) | Submit postal address lines for validation. | Send the supplied address lines as JSON to the Address Validation API and retain its decoded response. |
| [request_directions.py](skills/google-maps/scripts/request_directions.py) | Retrieve directions between two locations. | Submit origin, destination, and travel mode to the Directions API and retain the first route when one is available. |


</details>

<a id=google-search></a>

<details>
<summary><strong>google-search</strong></summary><br>



- Search the web or find images through a configured Google Programmable Search engine.

[Skill guide](skills/google-search/SKILL.md) · [Tool reference](skills/google-search/references/REFERENCE.md) · [Dependencies](skills/google-search/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [fetch.py](skills/google-search/scripts/fetch.py) | Execute a Google Custom Search request. | Validate the nonblank query and requested result bounds, retain any supplied search engine override, assemble search filters, send an HTTP GET request, and store the decoded JSON response. Image filters are included only for image searches. |


</details>

<a id=google-weather></a>

<details>
<summary><strong>google-weather</strong></summary><br>

---

- Resolve a location and retrieve current conditions, hourly or daily forecasts, recent hourly observations, and weather alerts.

[Skill guide](skills/google-weather/SKILL.md) · [Tool reference](skills/google-weather/references/REFERENCE.md) · [Dependencies](skills/google-weather/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [resolve_coordinates.py](skills/google-weather/scripts/resolve_coordinates.py) | Resolve an address to coordinates. | Delegate forward geocoding to GoogleMaps and retain the resolved geographic coordinates. |
| [fetch_current.py](skills/google-weather/scripts/fetch_current.py) | Retrieve current weather conditions. | Resolve the address and request current conditions using the specified measurement system and language. |
| [fetch_hourly_forecast.py](skills/google-weather/scripts/fetch_hourly_forecast.py) | Retrieve an hourly weather forecast. | Validate the forecast horizon, geocode the address, and request hourly forecast data. |
| [fetch_daily_forecast.py](skills/google-weather/scripts/fetch_daily_forecast.py) | Retrieve a daily weather forecast. | Validate the forecast horizon, geocode the address, and request daily forecast data. |
| [fetch_hourly_history.py](skills/google-weather/scripts/fetch_hourly_history.py) | Retrieve historical hourly weather. | Validate the historical horizon, geocode the address, and request hourly weather history. |
| [fetch_alerts.py](skills/google-weather/scripts/fetch_alerts.py) | Retrieve public weather alerts. | Resolve the address and request public alerts in the selected language. |


</details>

<a id=gov-data></a>

<details>
<summary><strong>gov-data</strong></summary><br>



- Search GovInfo publications, inspect a publication package, or browse records in a collection.

[Skill guide](skills/gov-data/SKILL.md) · [Tool reference](skills/gov-data/references/REFERENCE.md) · [Dependencies](skills/gov-data/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [validate_sort_field.py](skills/gov-data/scripts/validate_sort_field.py) | Validate a GovInfo search sort field. | Accept only score or lastModified. |
| [validate_sort_order.py](skills/gov-data/scripts/validate_sort_order.py) | Validate a GovInfo search sort direction. | Accept only ASC or DESC. |
| [fetch_search.py](skills/gov-data/scripts/fetch_search.py) | Search GovInfo publications. | Validate query, paging and sorting options, submit a JSON POST to the search endpoint, and package the decoded response. |
| [fetch_package_summary.py](skills/gov-data/scripts/fetch_package_summary.py) | Retrieve a GovInfo package summary. | Request the package summary endpoint by package identifier and package its decoded response. |
| [fetch_collection.py](skills/gov-data/scripts/fetch_collection.py) | Retrieve GovInfo collection packages. | Build the collection endpoint using the collection code and start-date path value, attach pagination parameters, and package the decoded response. |


</details>

<a id=grokipedia></a>

<details>
<summary><strong>grokipedia</strong></summary><br>



- Search Grokipedia for matching entries and retrieve a selected page for closer reading.

[Skill guide](skills/grokipedia/SKILL.md) · [Tool reference](skills/grokipedia/references/REFERENCE.md) · [Dependencies](skills/grokipedia/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [fetch_search.py](skills/grokipedia/scripts/fetch_search.py) | Search Grokipedia pages. | Validate required search arguments, instantiate GrokipediaClient without explicit credentials, invoke search, and package its response. |
| [fetch_page.py](skills/grokipedia/scripts/fetch_page.py) | Retrieve a Grokipedia page. | Validate the page and content flag, instantiate GrokipediaClient without explicit credentials, invoke get_page, and package its response. |


</details>

<a id=health-data></a>

<details>
<summary><strong>health-data</strong></summary><br>



- Inspect a health dataset’s metadata and retrieve rows from a Socrata-compatible public health portal.

[Skill guide](skills/health-data/SKILL.md) · [Tool reference](skills/health-data/references/REFERENCE.md) · [Dependencies](skills/health-data/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [normalize_domain.py](skills/health-data/scripts/normalize_domain.py) | Normalize a portal domain. | Strip surrounding whitespace, remove HTTP and HTTPS scheme strings and surrounding slashes, then require a nonempty value containing a dot. |
| [normalize_dataset_id.py](skills/health-data/scripts/normalize_dataset_id.py) | Normalize a dataset identifier. | Strip whitespace, remove .json substrings and surrounding slashes, and reject an empty result. |
| [fetch_metadata.py](skills/health-data/scripts/fetch_metadata.py) | Retrieve dataset metadata. | Normalize the domain and dataset identifier, construct the metadata endpoint, attach the application token if configured, issue a GET request, and decode JSON. |
| [fetch_rows.py](skills/health-data/scripts/fetch_rows.py) | Retrieve dataset rows. | Normalize endpoint identifiers, validate pagination, assemble optional SoQL clauses, issue a GET request with the configured application token when present, and package the decoded response. |


</details>

<a id=historical-weather></a>

<details>
<summary><strong>historical-weather</strong></summary><br>



- Resolve a place name and retrieve historical weather at daily or hourly intervals.

[Skill guide](skills/historical-weather/SKILL.md) · [Tool reference](skills/historical-weather/references/REFERENCE.md) · [Dependencies](skills/historical-weather/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [geocode_location.py](skills/historical-weather/scripts/geocode_location.py) | Resolve a location using Open-Meteo geocoding. | Request location candidates with a fixed twenty-second timeout, validate the response object and results list, retain coordinates and available timezone from the first candidate. |
| [fetch_historical.py](skills/historical-weather/scripts/fetch_historical.py) | Retrieve historical weather for one date. | Validate geographic bounds and the datetime.date input, use its ISO representation as both archive start and end date, and request daily and hourly metrics with a fixed thirty-second timeout. |
| [fetch.py](skills/historical-weather/scripts/fetch.py) | Retrieve historical weather for a named location. | Resolve the location, return a diagnostic dictionary if no usable coordinates are available, otherwise retrieve the requested date and attach geocoding metadata. |


</details>

<a id=internet-archive></a>

<details>
<summary><strong>internet-archive</strong></summary><br>



- Search Internet Archive holdings and narrow the results by collection or media type.

[Skill guide](skills/internet-archive/SKILL.md) · [Tool reference](skills/internet-archive/references/REFERENCE.md) · [Dependencies](skills/internet-archive/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [build_query.py](skills/internet-archive/scripts/build_query.py) | Construct an advanced-search expression. | Wrap the stripped keyword expression in parentheses and append nonblank media-type and collection clauses using AND. |
| [fetch.py](skills/internet-archive/scripts/fetch.py) | Search Internet Archive metadata. | Validate paging, select default or caller-supplied fields, construct the search expression, request JSON, and return it with operation metadata. |


</details>

<a id=nasa-firms></a>

<details>
<summary><strong>nasa-firms</strong></summary><br>



- Check sensor data availability and retrieve fire detections for an area. Convert FIRMS CSV results into rows and summaries.

[Skill guide](skills/nasa-firms/SKILL.md) · [Tool reference](skills/nasa-firms/references/REFERENCE.md) · [Dependencies](skills/nasa-firms/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [validate_source.py](skills/nasa-firms/scripts/validate_source.py) | Validate a FIRMS product source. | Trim and uppercase the supplied source and accept only the supported LANDSAT, MODIS and VIIRS identifiers. |
| [validate_sensor.py](skills/nasa-firms/scripts/validate_sensor.py) | Validate a FIRMS sensor selector. | Trim and uppercase the supplied sensor and accept only supported sensor identifiers. |
| [validate_area_coordinates.py](skills/nasa-firms/scripts/validate_area_coordinates.py) | Validate the FIRMS geographic selector. | Normalize world to lowercase or parse four finite geographic coordinates, require strict west-to-east and south-to-north ordering, and serialize using general numeric format. |
| [csv_to_rows.py](skills/nasa-firms/scripts/csv_to_rows.py) | Parse FIRMS CSV records. | Return no rows for blank text. Require at least two nonblank header fields and reject records containing extra cells. Convert field names to title case with spaces, retaining CSV string values and None for missing cells. |
| [summarize_rows.py](skills/nasa-firms/scripts/summarize_rows.py) | Summarize shaped FIRMS records. | Count rows and extract date, sensor, latitude and longitude from the first row using alternative display field names and truthiness-based fallbacks. |
| [fetch_area.py](skills/nasa-firms/scripts/fetch_area.py) | Retrieve FIRMS area fire-detection records. | Validate source, geographic selector, integer day range and optional date. Construct the authenticated area CSV path, retrieve and parse records, and package the response. |
| [fetch_data_availability.py](skills/nasa-firms/scripts/fetch_data_availability.py) | Retrieve FIRMS sensor data availability. | Validate sensor, construct the authenticated data_availability CSV path, retrieve and parse records, and package the result. |


</details>

<a id=national-map></a>

<details>
<summary><strong>national-map</strong></summary><br>



- Browse USGS National Map datasets and find downloadable products that cover a geographic bounding box.

[Skill guide](skills/national-map/SKILL.md) · [Tool reference](skills/national-map/references/REFERENCE.md) · [Dependencies](skills/national-map/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [validate_bbox.py](skills/national-map/scripts/validate_bbox.py) | Validate and serialize geographic bounds. | Allow an empty selection. Otherwise parse four finite coordinates, check geographic ranges and strict axis ordering, and serialize the numeric values. |
| [coalesce_records.py](skills/national-map/scripts/coalesce_records.py) | Extract dictionary records from a response. | Filter list payloads to dictionaries, select the first list under items, datasets, data, results, or products in a dictionary payload, or wrap a standalone dictionary. Return an empty list for other payloads. |
| [shape_dataset_rows.py](skills/national-map/scripts/shape_dataset_rows.py) | Shape dataset metadata records. | Extract dataset identifier, tag, name, category, type, and description using alternate provider field names. |
| [shape_product_rows.py](skills/national-map/scripts/shape_product_rows.py) | Shape product metadata records. | Extract title, dataset, format, publication date, size, download and metadata URLs, and bounding box using alternate provider field names. |
| [summarize_rows.py](skills/national-map/scripts/summarize_rows.py) | Summarize shaped TNM records. | Count rows and retain the first row's title, name or dataset and its dataset field. |
| [fetch_datasets.py](skills/national-map/scripts/fetch_datasets.py) | Retrieve TNMAccess dataset metadata. | Request the datasets endpoint, extract records, shape dataset rows, and package the result. |
| [fetch_products.py](skills/national-map/scripts/fetch_products.py) | Search TNMAccess products. | Validate geographic bounds and pagination, attach optional dataset, search and format filters, retrieve products, and shape metadata rows. |


</details>

<a id=naval-observatory></a>

<details>
<summary><strong>naval-observatory</strong></summary><br>



- Retrieve U.S. Naval Observatory celestial navigation data for a specified observation date, time, and location.

[Skill guide](skills/naval-observatory/SKILL.md) · [Tool reference](skills/naval-observatory/references/REFERENCE.md) · [Dependencies](skills/naval-observatory/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [validate_date.py](skills/naval-observatory/scripts/validate_date.py) | Validate an observation date. | Parse the supplied date and enforce the supported year range of 1800 through 2050. |
| [validate_time.py](skills/naval-observatory/scripts/validate_time.py) | Validate an observation time. | Match a 24-hour time with optional seconds and one to six fractional second digits. |
| [validate_coordinates.py](skills/naval-observatory/scripts/validate_coordinates.py) | Validate geographic coordinates. | Check that latitude and longitude are finite and within their respective geographic bounds. |
| [fetch_celnav.py](skills/naval-observatory/scripts/fetch_celnav.py) | Retrieve celestial-navigation data. | Validate observation inputs, send the date, time, and coordinate pair to the USNO celnav endpoint, check HTTP status and provider errors, and package the JSON object. |


</details>

<a id=nearby-objects></a>

<details>
<summary><strong>nearby-objects</strong></summary><br>



- Explore close approaches, small-body records, and fireball reports. Look up potential human exploration targets in NHATS.

[Skill guide](skills/nearby-objects/SKILL.md) · [Tool reference](skills/nearby-objects/references/REFERENCE.md) · [Dependencies](skills/nearby-objects/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [validate_nhats_options.py](skills/nearby-objects/scripts/validate_nhats_options.py) | Validate NHATS mission filters. | Store the supplied mission filters and check allowed delta-v, duration, stay, and launch-window values. |
| [fetch_close_approaches.py](skills/nearby-objects/scripts/fetch_close_approaches.py) | Retrieve small-body close approaches. | Validate dates, record limit, distance expression and sort field, then query cad.api and package its tabular response. |
| [fetch_object_lookup.py](skills/nearby-objects/scripts/fetch_object_lookup.py) | Retrieve small-body object details. | Validate the search selector, assemble optional physical, close-approach and discovery flags, and query sbdb.api. |
| [fetch_nhats_summary.py](skills/nearby-objects/scripts/fetch_nhats_summary.py) | Retrieve human-accessible target summaries. | Validate mission and magnitude filters and orbit condition code, then request NHATS summary data. |
| [fetch_nhats_object.py](skills/nearby-objects/scripts/fetch_nhats_object.py) | Retrieve accessibility data for a designated object. | Validate the object designation and mission filters and request individual NHATS data. |
| [fetch_fireballs.py](skills/nearby-objects/scripts/fetch_fireballs.py) | Retrieve fireball observations. | Validate the record limit and optional minimum date, then query fireball.api and package its tabular response. |


</details>

<a id=on-board></a>

<details>
<summary><strong>on-board</strong></summary><br>



- Equip applications with customized web search, file search, image generation, code execution, browser control, and shell tools. Import the shared implementations or expose selected tools through OpenAI, Grok, Claude, and Gemini adapters. Hosted backends use OpenAI; browser and subprocess operations run locally.

[Skill guide](skills/on-board/SKILL.md) · [Tool reference](skills/on-board/references/REFERENCE.md) · [Dependencies](skills/on-board/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | Functionality |
| --- | --- | --- |
| [scripts/onboard.py](skills/on-board/scripts/onboard.py) | Bundle-directory entry point and public exports. | execute_shell validates the required workspace with throw_if and delegates command execution; exports all application-facing classes. |
| [onboard_tools/__init__.py](skills/on-board/scripts/onboard_tools/__init__.py) | Unique application import namespace. | Exports OpenAIWorkflow, ToolSet, ProviderAdapter, HostedTools, ShellTools, BrowserTools, and Error without executing tools. |
| [scripts/tools/config.py](skills/on-board/scripts/tools/config.py) | Environment configuration. | Exposes OPENAI_API_KEY from the OS environment; HostedTools assigns it in its constructor. No credential arguments are added. |
| [scripts/tools/errors.py](skills/on-board/scripts/tools/errors.py) | Required-argument guards and contextual logging. | throw_if rejects missing/blank/empty required values; Error retains the original category across wrapping; Logger records module/class/method context without raw provider messages. |
| [scripts/tools/hosted.py](skills/on-board/scripts/tools/hosted.py) | Hosted search, indexing, interpretation, and artifacts. | Provides lazy client creation, web search with domain/location/context options, store creation, file upload/indexing, chunk search, hosted code interpretation, container-file downloads, and PNG generation. |
| [scripts/tools/local.py](skills/on-board/scripts/tools/local.py) | Local command and Python execution. | Runs executable argument lists without implicit shell expansion, selects workspace working directories, returns stdout/stderr/exit status, and handles Windows/POSIX timeout termination. |
| [scripts/tools/browser.py](skills/on-board/scripts/tools/browser.py) | Persistent browser control. | Opens/reuses Chromium; supports click, double-click, move, scroll, type, keypress, drag, wait, and viewport screenshots; releases resources after normal use or partial startup. |
| [scripts/tools/registry.py](skills/on-board/scripts/tools/registry.py) | Shared dispatch and cleanup. | Loads packaged contracts, binds all twelve tool operations, dispatches argument dictionaries, and closes browser/SDK resources even when browser cleanup fails. |
| [scripts/tools/providers.py](skills/on-board/scripts/tools/providers.py) | Four provider declaration/result adapters. | Formats OpenAI/Grok Responses, Claude Messages, and Gemini Interactions declarations; handles call IDs, JSON arguments, declared-tool restrictions, cached replay, native screenshot payloads, and correlated errors. |
| [scripts/tools/workflow.py](skills/on-board/scripts/tools/workflow.py) | Complete bounded OpenAI workflow. | Retains complete response history, dispatches requested calls, reports provider status or turn_limit, and closes owned resources in finally. |
| [scripts/tools/contracts.json](skills/on-board/scripts/tools/contracts.json) | Tool declaration contracts. | Defines the twelve tool names, descriptions, required fields, optional defaults, supported values, and parameter shapes used by adapters. |
| [agents/openai.yaml](skills/on-board/agents/openai.yaml) | Discovery metadata. | Provides the skill display name, short description, and example activation prompt. |
| [requirements.txt](skills/on-board/requirements.txt) | Runtime dependencies. | Installs the OpenAI SDK and Playwright; Chromium installation is separate. |
| [SKILL.md](skills/on-board/SKILL.md) | Agent workflow instructions. | Documents discovery, tool selection, execution, recovery, and application/runtime constraints. |
| [references/REFERENCE.md](skills/on-board/references/REFERENCE.md) | Complete application reference. | Documents installation, backend/provider differences, examples, every module and public interface, testing, and API sources. |
| [LICENSE](skills/on-board/LICENSE) | Standalone bundle licensing. | Includes the MIT license so the bundle remains independently distributable. |

Required arguments use the established `throw_if()` guard. Numeric limits, supported actions, file boundaries, and provider protocol checks remain operation-specific. Python headers follow the repository's Assembly/Filename/Author/date, copyright, license, and summary format.

All ten Python modules have **100% statement coverage** in the offline regression suite. Separate Chromium integration checks exercise a real browser. Coverage measures executed statements; live paid-provider requests require configured credentials and are not implied by this result.

</details>

<a id=open-aq></a>

<details>
<summary><strong>open-aq</strong></summary><br>



- Find OpenAQ monitoring locations by country, provider, or measured pollutant. Retrieve the latest readings by location or parameter.

[Skill guide](skills/open-aq/SKILL.md) · [Tool reference](skills/open-aq/references/REFERENCE.md) · [Dependencies](skills/open-aq/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [validate_coordinates.py](skills/open-aq/scripts/validate_coordinates.py) | Validate and serialize a coordinate pair. | Allow blank or parse two finite numeric coordinates, validate geographic ranges, and serialize latitude then longitude. |
| [validate_radius.py](skills/open-aq/scripts/validate_radius.py) | Validate the geographic search radius. | Delegate positive integer validation with maximum 100000. |
| [coalesce_results.py](skills/open-aq/scripts/coalesce_results.py) | Extract OpenAQ result objects. | Filter a list payload or a dictionary's results list to dictionaries. Return an empty list for other input. |
| [shape_resource_rows.py](skills/open-aq/scripts/shape_resource_rows.py) | Shape OpenAQ resource metadata. | Extract identifier, name, display name, code, resource label and date bounds. Include parameter count and first parameter for nonempty parameter lists. |
| [shape_location_rows.py](skills/open-aq/scripts/shape_location_rows.py) | Shape monitoring location records. | Extract location identifiers, names, locality, timezone, country, provider or owner, parameter metadata, coordinates and date bounds. |
| [shape_latest_rows.py](skills/open-aq/scripts/shape_latest_rows.py) | Shape latest measurement records. | Extract location and sensor identifiers, parameter metadata, measured value, unit, UTC datetime or supplied date value, period label, and coordinates. |
| [summarize_rows.py](skills/open-aq/scripts/summarize_rows.py) | Summarize shaped OpenAQ records. | Count rows and extract first-row resource, parameter and country labels using alternate display fields. |
| [fetch_countries.py](skills/open-aq/scripts/fetch_countries.py) | Retrieve OpenAQ country resources. | Validate pagination, attach optional provider and parameter filters, request countries and shape resource metadata. |
| [fetch_providers.py](skills/open-aq/scripts/fetch_providers.py) | Retrieve OpenAQ providers. | Validate page size and page number, request the providers endpoint, and shape resource metadata. |
| [fetch_parameters.py](skills/open-aq/scripts/fetch_parameters.py) | Retrieve OpenAQ parameters. | Validate page size and page number, request the parameters endpoint, and shape resource metadata. |
| [fetch_parameter_latest.py](skills/open-aq/scripts/fetch_parameter_latest.py) | Retrieve latest measurements by parameter. | Validate parameter identifier and pagination, request its latest endpoint, shape measurement records, and retain descriptive parameter metadata. |
| [fetch_locations.py](skills/open-aq/scripts/fetch_locations.py) | Retrieve OpenAQ monitoring locations. | Validate optional country identifier, coordinate pair, radius and pagination, attach optional provider and parameter filters, and shape location results. Radius is submitted even when coordinates are omitted. |
| [fetch_latest.py](skills/open-aq/scripts/fetch_latest.py) | Retrieve latest measurements by location. | Validate the location identifier, request its latest endpoint without pagination arguments, and shape measurement records. |


</details>

<a id=open-science></a>

<details>
<summary><strong>open-science</strong></summary><br>



- Look up a research dataset by accession and retrieve its metadata, assay details, or associated data.

[Skill guide](skills/open-science/SKILL.md) · [Tool reference](skills/open-science/references/REFERENCE.md) · [Dependencies](skills/open-science/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [validate_format.py](skills/open-science/scripts/validate_format.py) | Validate the requested output format. | Check that the supplied format is one of json, csv, tsv, or browser. |
| [coerce_response.py](skills/open-science/scripts/coerce_response.py) | Decode an OSDR HTTP response. | Decode JSON directly for application/json content. Otherwise attempt JSON decoding and fall back to response text. |
| [fetch_dataset.py](skills/open-science/scripts/fetch_dataset.py) | Retrieve a dataset by accession. | Validate the accession identifier, build the dataset endpoint, and package the retrieved data. |
| [fetch_metadata.py](skills/open-science/scripts/fetch_metadata.py) | Retrieve dataset metadata. | Parse the query into parameters, validate and attach the format, and request the metadata endpoint. |
| [fetch_assays.py](skills/open-science/scripts/fetch_assays.py) | Retrieve assay information. | Parse the query into parameters, validate and attach the format, and request the assays endpoint. |
| [fetch_data.py](skills/open-science/scripts/fetch_data.py) | Retrieve OSDR data. | Parse the query into parameters, validate and attach the format, and request the data endpoint. |


</details>

<a id=open-sky></a>

<details>
<summary><strong>open-sky</strong></summary><br>



- Retrieve aircraft positions, flight histories, airport arrivals and departures, or a flight track from OpenSky.

[Skill guide](skills/open-sky/SKILL.md) · [Tool reference](skills/open-sky/references/REFERENCE.md) · [Dependencies](skills/open-sky/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [validate_icao24.py](skills/open-sky/scripts/validate_icao24.py) | Validate an aircraft address. | Trim and lowercase the input and require six hexadecimal characters. |
| [validate_airport.py](skills/open-sky/scripts/validate_airport.py) | Validate an airport code. | Trim and uppercase the input and require four letters or digits. |
| [validate_time_range.py](skills/open-sky/scripts/validate_time_range.py) | Validate a flight query interval. | Validate both epoch values and require begin strictly less than end. |
| [validate_bbox.py](skills/open-sky/scripts/validate_bbox.py) | Validate a geographic bounding box. | Validate all four coordinates and require strict increasing latitude and longitude bounds. |
| [normalize_states.py](skills/open-sky/scripts/normalize_states.py) | Shape OpenSky aircraft state vectors. | Map the first seventeen positional state-vector fields to named dictionary keys, trim callsigns, use None for missing positions, and skip non-list entries. Additional positional fields are not retained. |
| [normalize_flights.py](skills/open-sky/scripts/normalize_flights.py) | Shape OpenSky flight records. | Skip non-dictionary records and map provider fields to named keys for aircraft, callsign, first and last seen times, estimated airports, distances and candidate counts. |
| [normalize_track.py](skills/open-sky/scripts/normalize_track.py) | Shape an OpenSky aircraft track. | Map path array positions to time, coordinates, barometric altitude, heading and ground status, skip non-list entries, and retain track metadata. Return empty items and None metadata for falsey payloads. |
| [fetch_states.py](skills/open-sky/scripts/fetch_states.py) | Retrieve OpenSky aircraft state vectors. | Apply optional aircraft address and epoch filters, require all four geographic bounds when any is supplied, submit extended=1 for truthy extended values, request state vectors and normalize the response. |
| [fetch_flights_aircraft.py](skills/open-sky/scripts/fetch_flights_aircraft.py) | Retrieve historical flights for an aircraft. | Validate aircraft address and epoch range, enforce a maximum interval of 172800 seconds, request aircraft flights, and normalize records. |
| [fetch_arrivals_airport.py](skills/open-sky/scripts/fetch_arrivals_airport.py) | Retrieve historical arrivals at an airport. | Validate airport code and epoch range, enforce a maximum interval of 172800 seconds, request arrivals, and normalize records. |
| [fetch_departures_airport.py](skills/open-sky/scripts/fetch_departures_airport.py) | Retrieve historical departures from an airport. | Validate airport code and epoch range, request departures, and normalize records. No maximum interval is enforced locally. |
| [fetch_track_aircraft.py](skills/open-sky/scripts/fetch_track_aircraft.py) | Retrieve an aircraft track. | Validate the aircraft address and optional epoch, use zero when time_value is None, request the track endpoint, and normalize path records. |


</details>

<a id=open-weather></a>

<details>
<summary><strong>open-weather</strong></summary><br>



- Find a location with Open-Meteo and retrieve current conditions or hourly and daily forecasts.

[Skill guide](skills/open-weather/SKILL.md) · [Tool reference](skills/open-weather/references/REFERENCE.md) · [Dependencies](skills/open-weather/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [geocode_location.py](skills/open-weather/scripts/geocode_location.py) | Resolve a location using Open-Meteo geocoding. | Request location candidates with a fixed twenty-second timeout, validate the response object and results list, retain coordinates and available timezone from the first candidate. |
| [fetch_current.py](skills/open-weather/scripts/fetch_current.py) | Retrieve current weather by coordinates. | Validate coordinates and timezone, submit current variables and preceding-day setting to the forecast endpoint using a fixed thirty-second timeout, and package the response. |
| [fetch_hourly.py](skills/open-weather/scripts/fetch_hourly.py) | Retrieve hourly weather by coordinates. | Validate coordinates and timezone, submit configured hourly variables and requested forecast and preceding days using a fixed thirty-second timeout. |
| [fetch_daily.py](skills/open-weather/scripts/fetch_daily.py) | Retrieve daily weather by coordinates. | Validate coordinates and timezone, submit configured daily variables and requested forecast and preceding days using a fixed thirty-second timeout. |
| [fetch.py](skills/open-weather/scripts/fetch.py) | Retrieve weather for a named location. | Geocode the location, return a diagnostic dictionary if no usable coordinates are available, otherwise dispatch the selected weather mode and attach geocoding metadata. |


</details>

<a id=purple-air></a>

<details>
<summary><strong>purple-air</strong></summary><br>



- Find PurpleAir sensors within a bounding box, select measurement fields, and summarize readings for a sensor or an area.

[Skill guide](skills/purple-air/SKILL.md) · [Tool reference](skills/purple-air/references/REFERENCE.md) · [Dependencies](skills/purple-air/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [validate_bbox.py](skills/purple-air/scripts/validate_bbox.py) | Validate a northwest/southeast bounding box. | Validate all four coordinates and require west longitude less than east longitude and north latitude greater than south latitude. |
| [normalize_fields.py](skills/purple-air/scripts/normalize_fields.py) | Normalize a sensor field selection. | Use default fields when the requested string is blank, trim comma-separated names, discard blank entries, require at least one field, and retain the joined selection. |
| [shape_sensor_list_rows.py](skills/purple-air/scripts/shape_sensor_list_rows.py) | Shape PurpleAir sensor list records. | Map each array record to provider field names by position, fill missing cells with None, and extract fixed display columns. |
| [shape_sensor_detail_rows.py](skills/purple-air/scripts/shape_sensor_detail_rows.py) | Shape an individual sensor record. | Extract the sensor object and fixed detail fields, using the retained sensor index when the response omits it. |
| [summarize_rows.py](skills/purple-air/scripts/summarize_rows.py) | Summarize shaped sensor records. | Count rows, retain the first nonempty sensor name or index, and compute maximum finite PM2.5 using the list field or CF 1 A detail field. |
| [fetch_sensors.py](skills/purple-air/scripts/fetch_sensors.py) | Retrieve sensors within a geographic bounding box. | Validate bounding coordinates and integer filters, normalize requested fields, request sensors, and shape the returned array records. |
| [fetch_sensor.py](skills/purple-air/scripts/fetch_sensor.py) | Retrieve an individual PurpleAir sensor. | Validate sensor index, normalize fields, request its endpoint, and shape detail metadata. |


</details>

<a id=satellite-center></a>

<details>
<summary><strong>satellite-center</strong></summary><br>



- List observatories and ground stations and retrieve location data for selected objects.

[Skill guide](skills/satellite-center/SKILL.md) · [Tool reference](skills/satellite-center/references/REFERENCE.md) · [Dependencies](skills/satellite-center/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [fetch_observatories.py](skills/satellite-center/scripts/fetch_observatories.py) | Retrieve the spacecraft observatory inventory. | Construct SscWs with the current user-agent and timeout, request observatory metadata, check the returned dictionary and status, and retain its Observatory records. |
| [fetch_ground_stations.py](skills/satellite-center/scripts/fetch_ground_stations.py) | Retrieve the ground-station inventory. | Construct SscWs with the current user-agent and timeout, request ground-station metadata, check the returned dictionary and status, and retain its GroundStation records. |
| [fetch_locations.py](skills/satellite-center/scripts/fetch_locations.py) | Retrieve spacecraft location data. | Validate SSC identifiers, coordinate systems, UTC interval, and resolution factor. Construct the REST endpoint and return its decoded response after checking HTTP and provider status. |


</details>

<a id=socrata-data></a>

<details>
<summary><strong>socrata-data</strong></summary><br>



- Inspect a dataset’s metadata and query rows by portal domain and dataset identifier across Socrata-compatible sites.

[Skill guide](skills/socrata-data/SKILL.md) · [Tool reference](skills/socrata-data/references/REFERENCE.md) · [Dependencies](skills/socrata-data/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [normalize_domain.py](skills/socrata-data/scripts/normalize_domain.py) | Normalize a portal domain. | Strip surrounding whitespace, remove HTTP and HTTPS scheme strings and surrounding slashes, then require a nonempty value containing a dot. |
| [normalize_dataset_id.py](skills/socrata-data/scripts/normalize_dataset_id.py) | Normalize a dataset identifier. | Strip whitespace, remove .json substrings and surrounding slashes, and reject an empty result. |
| [fetch_metadata.py](skills/socrata-data/scripts/fetch_metadata.py) | Retrieve dataset metadata. | Normalize the domain and dataset identifier, construct the metadata endpoint, attach the application token if configured, issue a GET request, and decode JSON. |
| [fetch_rows.py](skills/socrata-data/scripts/fetch_rows.py) | Retrieve dataset rows. | Normalize endpoint identifiers, validate pagination, assemble optional SoQL clauses, issue a GET request with the configured application token when present, and package the decoded response. |


</details>

<a id=space-weather></a>

<details>
<summary><strong>space-weather</strong></summary><br>



- Retrieve NASA DONKI space weather records for a selected event type and date range.

[Skill guide](skills/space-weather/SKILL.md) · [Tool reference](skills/space-weather/references/REFERENCE.md) · [Dependencies](skills/space-weather/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [fetch_endpoint.py](skills/space-weather/scripts/fetch_endpoint.py) | Retrieve a DONKI endpoint response. | Validate the endpoint and paired date interval, add applicable IPS, CMEAnalysis, or notification filters, request JSON, check provider errors, and exclude the API key from returned parameters. |
| [fetch.py](skills/space-weather/scripts/fetch.py) | Dispatch a DONKI retrieval operation. | Map the selected operation to its provider endpoint and delegate with date and endpoint-specific filters. |


</details>

<a id=star-chart></a>

<details>
<summary><strong>star-chart</strong></summary><br>



- Search for an astronomical object and retrieve a static sky chart by object name or coordinates.

[Skill guide](skills/star-chart/SKILL.md) · [Tool reference](skills/star-chart/references/REFERENCE.md) · [Dependencies](skills/star-chart/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [search_object.py](skills/star-chart/scripts/search_object.py) | Search for an astronomical object. | Request the XML search endpoint, parse status and star metadata, and retain returned coordinates when a star element exists. |
| [fetch_object_chart.py](skills/star-chart/scripts/fetch_object_chart.py) | Construct an interactive object chart and search for the object. | Prepare the chart URL without fetching the chart page, then execute the XML object search. The search updates instance URL and parameters before packaging the result. |
| [fetch_coordinate_chart.py](skills/star-chart/scripts/fetch_coordinate_chart.py) | Construct an interactive coordinate chart URL. | Prepare a coordinate chart URL with marker and overlay settings. Grid, line and boundary flags use inverted numeric encoding. No HTTP request is issued. |
| [fetch_static_chart.py](skills/star-chart/scripts/fetch_static_chart.py) | Construct a static chart image URL. | Prepare a static image URL with coordinates, dimensions, magnitude threshold, imagery source, and overlays without downloading the image. |


</details>

<a id=star-map></a>

<details>
<summary><strong>star-map</strong></summary><br>



- Generate interactive sky map links for an object or sky position and retrieve a snapshot.

[Skill guide](skills/star-map/SKILL.md) · [Tool reference](skills/star-map/references/REFERENCE.md) · [Dependencies](skills/star-map/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [extract_links.py](skills/star-map/scripts/extract_links.py) | Extract image-format links from HTML. | Match anchor elements labeled JPEG, PNG, GIF, BMP, or TIFF, resolve their references against the base URL, and retain the last link for each lowercase format. |
| [fetch_object_link.py](skills/star-map/scripts/fetch_object_link.py) | Retrieve an interactive object map page. | Construct a named-object URL with marker and zoom options, issue a GET request, and return metadata and an HTML preview. |
| [fetch_coordinate_link.py](skills/star-map/scripts/fetch_coordinate_link.py) | Retrieve an interactive coordinate map page. | Construct a coordinate-centered URL with marker, grid, and constellation options, issue a GET request, and return metadata and an HTML preview. |
| [fetch_snapshot.py](skills/star-map/scripts/fetch_snapshot.py) | Retrieve snapshot image links. | Request the coordinate-centered snapshot page, extract image-format links, and prefer PNG over JPEG without downloading the linked images. |


</details>

<a id=the-news></a>

<details>
<summary><strong>the-news</strong></summary><br>



- Search for news articles using the filters available for the selected news endpoint.

[Skill guide](skills/the-news/SKILL.md) · [Tool reference](skills/the-news/references/REFERENCE.md) · [Dependencies](skills/the-news/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [fetch.py](skills/the-news/scripts/fetch.py) | Retrieve news articles, headlines, or sources. | Select the requested endpoint, assemble only its applicable filters with the configured API token, send an HTTP GET request, check its status, and return decoded JSON. |


</details>

<a id=tides-and-currents></a>

<details>
<summary><strong>tides-and-currents</strong></summary><br>



- Look up a NOAA station and compare observed water levels with predicted tides for a chosen date range and datum.

[Skill guide](skills/tides-and-currents/SKILL.md) · [Tool reference](skills/tides-and-currents/references/REFERENCE.md) · [Dependencies](skills/tides-and-currents/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [validate_station_id.py](skills/tides-and-currents/scripts/validate_station_id.py) | Validate a NOAA station identifier. | Trim the identifier and require the permitted characters and length. |
| [validate_date_range.py](skills/tides-and-currents/scripts/validate_date_range.py) | Validate a NOAA calendar date interval. | Require eight digits for each date, parse valid calendar dates, and reject reversed intervals. |
| [validate_datum.py](skills/tides-and-currents/scripts/validate_datum.py) | Validate the vertical datum. | Trim and uppercase the datum and accept only the listed codes. |
| [validate_interval.py](skills/tides-and-currents/scripts/validate_interval.py) | Validate the prediction interval. | Trim and lowercase the interval and accept only the supported codes. |
| [shape_station_rows.py](skills/tides-and-currents/scripts/shape_station_rows.py) | Shape NOAA station metadata. | Use the first stations list entry, a stations dictionary, or the top-level payload. Construct one display-oriented station row even when metadata is empty. |
| [shape_data_rows.py](skills/tides-and-currents/scripts/shape_data_rows.py) | Shape observations or predictions. | Read data or, when data is None, predictions. Skip non-dictionaries and convert field names to title case with spaces. |
| [summarize_rows.py](skills/tides-and-currents/scripts/summarize_rows.py) | Summarize shaped NOAA records. | Count rows and extract first-row station, value and time with truthiness-based alternative-field selection. |
| [fetch_station.py](skills/tides-and-currents/scripts/fetch_station.py) | Retrieve NOAA station metadata. | Validate station ID, request its metadata JSON endpoint, shape one station row, and package the response. |
| [fetch_water_level.py](skills/tides-and-currents/scripts/fetch_water_level.py) | Retrieve water-level observations. | Validate station, dates, datum, units and timezone. Request the water_level product and shape the returned observation records. |
| [fetch_tide_predictions.py](skills/tides-and-currents/scripts/fetch_tide_predictions.py) | Retrieve tide predictions. | Validate station, dates, datum, units, timezone and interval. Request the predictions product and shape the returned records. |


</details>

<a id=united-nations></a>

<details>
<summary><strong>united-nations</strong></summary><br>



- Download UNdata datasets or submit an SDMX query for statistical data.

[Skill guide](skills/united-nations/SKILL.md) · [Tool reference](skills/united-nations/references/REFERENCE.md) · [Dependencies](skills/united-nations/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [normalize_query_path.py](skills/united-nations/scripts/normalize_query_path.py) | Normalize a relative resource path. | Strip surrounding whitespace and leading slashes, then reject an empty result, full HTTP or HTTPS URL, or parent-directory markers. |
| [fetch_datasets.py](skills/united-nations/scripts/fetch_datasets.py) | Retrieve content from the configured UNdata catalog URL. | Send a GET request to the download handler without query parameters. Decode application/json or text/json responses, otherwise retain response text. |
| [fetch_sdmx_query.py](skills/united-nations/scripts/fetch_sdmx_query.py) | Retrieve content using an appended UNdata query path. | Normalize the relative query path, append it to the configured download-handler URL, and issue a GET request. Decode JSON content or retain response text. |


</details>

<a id=us-census></a>

<details>
<summary><strong>us-census</strong></summary><br>



- Inspect Census variable definitions and request tables for selected fields, filters, and geographic areas.

[Skill guide](skills/us-census/SKILL.md) · [Tool reference](skills/us-census/references/REFERENCE.md) · [Dependencies](skills/us-census/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [normalize_fields.py](skills/us-census/scripts/normalize_fields.py) | Parse Census variable selection. | Split comma-separated names, trim and discard blank entries, retain the resulting list, and reject an empty selection. |
| [parse_predicates.py](skills/us-census/scripts/parse_predicates.py) | Parse additional Census predicates. | Reset the predicate dictionary, parse nonblank lines on the first equals sign, trim names and values, and reject missing separators or blank keys and values. |
| [shape_table.py](skills/us-census/scripts/shape_table.py) | Convert Census table rows to records. | Use the first list row as column names, convert subsequent list rows to dictionaries, fill missing cells with empty strings, and ignore extra cells and non-list data rows. |
| [fetch_variables.py](skills/us-census/scripts/fetch_variables.py) | Retrieve Census variable metadata. | Validate vintage and dataset path, request variables.json without an API key, and reject non-object or error-bearing JSON. |
| [fetch_data.py](skills/us-census/scripts/fetch_data.py) | Retrieve Census geographic data. | Validate dataset identifiers, parse predicates and variables, require target geography, and attach optional parent geography and configured API key. Require a JSON table with a list header row and shape its records. |


</details>

<a id=us-congress></a>

<details>
<summary><strong>us-congress</strong></summary><br>



- Browse Congresses and search bills, laws, and committee reports. Retrieve individual records by their legislative identifiers.

[Skill guide](skills/us-congress/SKILL.md) · [Tool reference](skills/us-congress/references/REFERENCE.md) · [Dependencies](skills/us-congress/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [normalize_bill_type.py](skills/us-congress/scripts/normalize_bill_type.py) | Validate a bill type. | Accept only supported lowercase bill and resolution type codes without changing their values. |
| [normalize_law_type.py](skills/us-congress/scripts/normalize_law_type.py) | Validate a law type. | Accept only pub or priv without changing the supplied value. |
| [normalize_report_type.py](skills/us-congress/scripts/normalize_report_type.py) | Validate a committee report type. | Accept only hrpt, srpt, or erpt without changing the supplied value. |
| [fetch_congresses.py](skills/us-congress/scripts/fetch_congresses.py) | Retrieve Congress records. | Build the us-congress endpoint with common list parameters and descending update-date sorting. |
| [fetch_bills.py](skills/us-congress/scripts/fetch_bills.py) | Retrieve bills for a Congress. | Build the Congress-specific bill endpoint, optionally restrict bill type, and attach paging, sort, and nonblank update-date-time filters. |
| [fetch_bill.py](skills/us-congress/scripts/fetch_bill.py) | Retrieve an individual bill. | Validate the bill type and construct the endpoint for the supplied Congress and bill number. |
| [fetch_laws.py](skills/us-congress/scripts/fetch_laws.py) | Retrieve laws for a Congress. | Build the law collection endpoint, optionally restrict law type, and attach common list parameters. |
| [fetch_law.py](skills/us-congress/scripts/fetch_law.py) | Retrieve an individual law. | Validate the law type and construct the endpoint for the supplied Congress and law number. |
| [fetch_reports.py](skills/us-congress/scripts/fetch_reports.py) | Retrieve committee reports for a Congress. | Build the committee-report collection endpoint, optionally restrict report type, and attach paging and conference filters. |
| [fetch_report.py](skills/us-congress/scripts/fetch_report.py) | Retrieve an individual committee report. | Validate report type and construct the endpoint for the supplied Congress and report number. |


</details>

<a id=usgs-earthquakes></a>

<details>
<summary><strong>usgs-earthquakes</strong></summary><br>



- Read USGS earthquake feeds or run a filtered event search. Convert timestamps and summarize earthquake features.

[Skill guide](skills/usgs-earthquakes/SKILL.md) · [Tool reference](skills/usgs-earthquakes/references/REFERENCE.md) · [Dependencies](skills/usgs-earthquakes/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [validate_feed.py](skills/usgs-earthquakes/scripts/validate_feed.py) | Validate a predefined feed filename. | Accept only the predefined combinations of magnitude/category prefix and hour, day, week, or month periods. |
| [validate_magnitude.py](skills/usgs-earthquakes/scripts/validate_magnitude.py) | Validate an earthquake magnitude filter. | Require a finite magnitude from zero through ten. |
| [epoch_millis_to_iso.py](skills/usgs-earthquakes/scripts/epoch_millis_to_iso.py) | Convert an epoch timestamp to UTC ISO text. | Convert milliseconds since the Unix epoch to seconds and produce a timezone-aware UTC ISO string. Return an empty string on missing or invalid input. |
| [shape_feature_rows.py](skills/usgs-earthquakes/scripts/shape_feature_rows.py) | Shape earthquake GeoJSON features. | Extract event properties, longitude, latitude, depth, and UTC timestamps into display-oriented dictionaries. |
| [summarize_features.py](skills/usgs-earthquakes/scripts/summarize_features.py) | Summarize shaped earthquake rows. | Count rows, find the greatest convertible magnitude and associated place, and retain the first nonempty event time encountered. |
| [fetch_feed.py](skills/usgs-earthquakes/scripts/fetch_feed.py) | Retrieve a predefined earthquake feed. | Validate the feed filename, request the summary feed, require a successful GeoJSON object with a features list, and package the result. |
| [fetch_search.py](skills/usgs-earthquakes/scripts/fetch_search.py) | Search USGS earthquake events. | Parse and compare date bounds, validate magnitude and ordering filters, require paired radial coordinates when supplied, request GeoJSON, and package its features. |


</details>

<a id=usgs-science-base></a>

<details>
<summary><strong>usgs-science-base</strong></summary><br>



- Search the USGS ScienceBase catalog or retrieve a single item by ID. Combine pages and summarize item records.

[Skill guide](skills/usgs-science-base/SKILL.md) · [Tool reference](skills/usgs-science-base/references/REFERENCE.md) · [Dependencies](skills/usgs-science-base/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [coalesce_records.py](skills/usgs-science-base/scripts/coalesce_records.py) | Extract dictionary records from a response. | Filter list payloads to dictionaries, select the first list under items, results, or data in a dictionary payload, or wrap a standalone dictionary. Return an empty list for other payloads. |
| [shape_single_item.py](skills/usgs-science-base/scripts/shape_single_item.py) | Shape a ScienceBase item. | Extract item metadata, flag non-None spatial metadata, count file, web-link and contact lists, and retain the raw item. Non-dictionary input is replaced with an empty dictionary. |
| [shape_item_rows.py](skills/usgs-science-base/scripts/shape_item_rows.py) | Shape ScienceBase item records. | Apply single-item shaping to each supplied record. |
| [summarize_rows.py](skills/usgs-science-base/scripts/summarize_rows.py) | Summarize shaped ScienceBase records. | Count rows and rows with spatial metadata, and retain the first title and type. |
| [fetch_items.py](skills/usgs-science-base/scripts/fetch_items.py) | Search ScienceBase catalog items. | Validate pagination, request JSON with optional query and fields, extract records, and package shaped item rows. |
| [fetch_item.py](skills/usgs-science-base/scripts/fetch_item.py) | Retrieve a single ScienceBase catalog item. | Require an item identifier, request its catalog path, shape the decoded item, and package one row. |


</details>

<a id=usgs-water-data></a>

<details>
<summary><strong>usgs-water-data</strong></summary><br>



- Find monitoring sites, inspect time series metadata, and retrieve the latest continuous or daily water measurements.

[Skill guide](skills/usgs-water-data/SKILL.md) · [Tool reference](skills/usgs-water-data/references/REFERENCE.md) · [Dependencies](skills/usgs-water-data/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [validate_collection.py](skills/usgs-water-data/scripts/validate_collection.py) | Validate an OGC collection identifier. | Accept only the four supported monitoring and observation collection identifiers. |
| [validate_parameter_code.py](skills/usgs-water-data/scripts/validate_parameter_code.py) | Validate an optional parameter code. | Accept a blank value or a truthy string matching exactly five digits. Return the original value. |
| [coalesce_records.py](skills/usgs-water-data/scripts/coalesce_records.py) | Extract dictionary records from a response. | Filter list payloads to dictionaries, select the first list under supported collection keys in dictionary payloads, or wrap a standalone dictionary. Return an empty list for other payloads. |
| [shape_monitoring_locations.py](skills/usgs-water-data/scripts/shape_monitoring_locations.py) | Shape monitoring location records. | Read nested properties or the record itself, prefer geometry coordinates, and fall back to alternate provider property names for location metadata. |
| [shape_time_series_metadata.py](skills/usgs-water-data/scripts/shape_time_series_metadata.py) | Shape time-series metadata records. | Extract location, parameter, statistic, unit, and time bounds using alternate provider field names. |
| [shape_latest_values.py](skills/usgs-water-data/scripts/shape_latest_values.py) | Shape latest observation records. | Extract location, parameter, statistic, measured value, unit, time, and approval status using alternate provider field names and truthiness-based fallbacks. |
| [summarize_rows.py](skills/usgs-water-data/scripts/summarize_rows.py) | Summarize shaped water data rows. | Count records and retain the first row's location, parameter, value, and time as strings, using empty strings when missing or falsey. |
| [fetch_monitoring_locations.py](skills/usgs-water-data/scripts/fetch_monitoring_locations.py) | Retrieve monitoring locations. | Request the monitoring-locations collection using optional geographic and site filters, extract records, and shape location metadata. |
| [fetch_time_series_metadata.py](skills/usgs-water-data/scripts/fetch_time_series_metadata.py) | Retrieve time-series metadata. | Request the time-series-metadata collection using a required monitoring location identifier, optional parameter code and validated limit, then shape time-series metadata records. |
| [fetch_latest_continuous.py](skills/usgs-water-data/scripts/fetch_latest_continuous.py) | Retrieve latest continuous observations. | Request the latest-continuous collection using a required monitoring location identifier, optional parameter code and validated limit, then shape latest observation records. |
| [fetch_latest_daily.py](skills/usgs-water-data/scripts/fetch_latest_daily.py) | Retrieve latest daily observations. | Request the latest-daily collection using a required monitoring location identifier, optional parameter code and validated limit, then shape latest observation records. |


</details>

<a id=uv-index></a>

<details>
<summary><strong>uv-index</strong></summary><br>



- Retrieve hourly or daily EPA UV Index forecasts by ZIP code or by city and state.

[Skill guide](skills/uv-index/SKILL.md) · [Tool reference](skills/uv-index/references/REFERENCE.md) · [Dependencies](skills/uv-index/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [shape_rows.py](skills/uv-index/scripts/shape_rows.py) | Shape provider records for display. | Skip non-dictionary records and replace underscores in field names with spaces before applying title case. Preserve associated values unless transformed keys collide. |
| [summarize_rows.py](skills/uv-index/scripts/summarize_rows.py) | Summarize UV forecast rows. | Count rows, retain the first nonempty location and alert, and find the maximum finite convertible UV value using supported alternate field names. |
| [fetch_daily_zip.py](skills/uv-index/scripts/fetch_daily_zip.py) | Retrieve daily UV forecasts by ZIP code. | Validate the location, encode its values as URL path segments, request the EPA daily endpoint, and shape and summarize the returned records. |
| [fetch_daily_city_state.py](skills/uv-index/scripts/fetch_daily_city_state.py) | Retrieve daily UV forecasts by city and state. | Validate the location, encode its values as URL path segments, request the EPA daily endpoint, and shape and summarize the returned records. |
| [fetch_hourly_zip.py](skills/uv-index/scripts/fetch_hourly_zip.py) | Retrieve hourly UV forecasts by ZIP code. | Validate the location, encode its values as URL path segments, request the EPA hourly endpoint, and shape and summarize the returned records. |
| [fetch_hourly_city_state.py](skills/uv-index/scripts/fetch_hourly_city_state.py) | Retrieve hourly UV forecasts by city and state. | Validate the location, encode its values as URL path segments, request the EPA hourly endpoint, and shape and summarize the returned records. |


</details>

<a id=web-crawler></a>

<details>
<summary><strong>web-crawler</strong></summary><br>



- Follow links across multiple pages and collect page content. Use optional Playwright rendering for JavaScript-driven sites.

[Skill guide](skills/web-crawler/SKILL.md) · [Tool reference](skills/web-crawler/references/REFERENCE.md) · [Dependencies](skills/web-crawler/requirements.txt) · [Back to index](#skill-index)


| Component | What it does | How it works |
| --- | --- | --- |
| [fetch.py](skills/web-crawler/scripts/fetch.py) | Retrieve a page using HTTP or Chromium. | Use Playwright when enabled, storing rendered HTML and a parsed document. Otherwise delegate to WebFetcher.fetch. |
| [render_with_playwright.py](skills/web-crawler/scripts/render_with_playwright.py) | Render a web page using Chromium. | Launch Chromium, navigate to the requested URL, wait for network idle, obtain the rendered HTML, and close the browser on success. |
| [scrape_page.py](skills/web-crawler/scripts/scrape_page.py) | Retrieve and extract a single page. | Collect response metadata, links, selected text and HTML groups, and content size. Truncate HTML by UTF-8 byte count before extraction when the positive limit is exceeded. Record failures in the result. |
| [crawl.py](skills/web-crawler/scripts/crawl.py) | Traverse and extract linked pages. | Process the normalized seed and optionally discovered links in breadth-first order, respecting depth, page, and host limits. Store collected pages and a traversal summary. |


</details>

<a id=web-fetcher></a>

<details>
<summary><strong>web-fetcher</strong></summary><br>



- Fetch a single page and extract text, headings, tables, links, images, or structured data from its HTML.

[Skill guide](skills/web-fetcher/SKILL.md) · [Tool reference](skills/web-fetcher/references/REFERENCE.md) · [Dependencies](skills/web-fetcher/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [fetch.py](skills/web-fetcher/scripts/fetch.py) | Retrieve a web page over HTTP. | Send a GET request with configured headers and timeout, check its status, store HTML and a BeautifulSoup tree, and wrap the response in Result. |
| [html_to_text.py](skills/web-fetcher/scripts/html_to_text.py) | Convert HTML into plain text. | Remove script and style blocks, strip markup, and collapse whitespace, storing the resulting text. |
| [coerce_items.py](skills/web-fetcher/scripts/coerce_items.py) | Convert extraction values into strings. | Convert a scalar into a single string, convert non-None list entries to strings, or return an empty list for None. |
| [extract_title.py](skills/web-fetcher/scripts/extract_title.py) | Extract the HTML page title. | Read the title through BeautifulSoup, falling back to a regular-expression search, and collapse whitespace. |
| [truncate_text.py](skills/web-fetcher/scripts/truncate_text.py) | Limit text to a character count. | Return the original text when it fits. Otherwise slice to the requested count and append a truncation marker. |
| [normalize_url.py](skills/web-fetcher/scripts/normalize_url.py) | Resolve a hyperlink to an HTTP URL. | Resolve relative references against the base URL, remove fragments, and supply a root path when absent. Reject unsupported schemes and hostless URLs. |
| [same_domain.py](skills/web-fetcher/scripts/same_domain.py) | Compare the network locations of two URLs. | Compare parsed network locations case-insensitively. Ports remain part of the comparison. |
| [extract_links.py](skills/web-fetcher/scripts/extract_links.py) | Extract unique page hyperlinks. | Parse anchor elements, resolve their references, and retain valid distinct URLs in discovery order. |
| [extract_structured_data.py](skills/web-fetcher/scripts/extract_structured_data.py) | Extract selected HTML element groups. | Run registered extractors for requested method names, ignore unknown names, and deduplicate each group while retaining discovery order. |
| [scrape_paragraphs.py](skills/web-fetcher/scripts/scrape_paragraphs.py) | Extract paragraphs from a web page. | Fetch the page and return distinct paragraph text in discovery order. |
| [scrape_lists.py](skills/web-fetcher/scripts/scrape_lists.py) | Extract lists from a web page. | Fetch the page and return distinct individual list-item text in discovery order. |
| [scrape_tables.py](skills/web-fetcher/scripts/scrape_tables.py) | Extract tables from a web page. | Fetch the page and return distinct individual table header and data cell text in discovery order. |
| [scrape_articles.py](skills/web-fetcher/scripts/scrape_articles.py) | Extract articles from a web page. | Fetch the page and return distinct article element text in discovery order. |
| [scrape_headings.py](skills/web-fetcher/scripts/scrape_headings.py) | Extract headings from a web page. | Fetch the page and return distinct heading text from h1 through h6 elements in discovery order. |
| [scrape_divisions.py](skills/web-fetcher/scripts/scrape_divisions.py) | Extract divisions from a web page. | Fetch the page and return distinct div element text in discovery order. |
| [scrape_sections.py](skills/web-fetcher/scripts/scrape_sections.py) | Extract sections from a web page. | Fetch the page and return distinct section element text in discovery order. |
| [scrape_blockquotes.py](skills/web-fetcher/scripts/scrape_blockquotes.py) | Extract blockquotes from a web page. | Fetch the page and return distinct blockquote text in discovery order. |
| [scrape_hyperlinks.py](skills/web-fetcher/scripts/scrape_hyperlinks.py) | Extract hyperlinks from a web page. | Fetch the page and return distinct absolute HTTP or HTTPS anchor URLs in discovery order. |
| [scrape_images.py](skills/web-fetcher/scripts/scrape_images.py) | Extract images from a web page. | Fetch the page and return distinct absolute HTTP or HTTPS image source URLs in discovery order. |


</details>

<a id=wikipedia></a>

<details>
<summary><strong>wikipedia</strong></summary><br>



- Retrieve Wikipedia articles as LangChain documents for a search query.

[Skill guide](skills/wikipedia/SKILL.md) · [Tool reference](skills/wikipedia/references/REFERENCE.md) · [Dependencies](skills/wikipedia/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [fetch.py](skills/wikipedia/scripts/fetch.py) | Retrieve Wikipedia article documents. | Resolve per-request overrides against constructor defaults, construct WikipediaRetriever, invoke it with the search text, and store the resulting documents. |


</details>

<a id=wonder></a>

<details>
<summary><strong>wonder</strong></summary><br>



- Build an XML request for a CDC WONDER dataset, retrieve a template, or submit a completed query.

[Skill guide](skills/wonder/SKILL.md) · [Tool reference](skills/wonder/references/REFERENCE.md) · [Dependencies](skills/wonder/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [normalize_dataset_id.py](skills/wonder/scripts/normalize_dataset_id.py) | Validate a CDC WONDER dataset identifier. | Require uppercase D followed by one to four digits. Preserve the accepted identifier. |
| [build_template.py](skills/wonder/scripts/build_template.py) | Build a local XML request template. | Validate the dataset identifier and construct XML containing data-use acceptance, B_1, M_1, and totals parameters. No network request is issued. |
| [fetch_template.py](skills/wonder/scripts/fetch_template.py) | Package a local CDC WONDER request template. | Build the dataset URL, generate the XML template, and package it with notes about POST submission. No metadata is retrieved from the provider. |
| [submit_query.py](skills/wonder/scripts/submit_query.py) | Submit a CDC WONDER XML query. | Validate the dataset and nonblank XML, POST form data with acceptance of data-use restrictions set to true, and retain the raw response text without parsing XML. |


</details>

<a id=world-population></a>

<details>
<summary><strong>world-population</strong></summary><br>



- Browse or search the WorldPop catalog and inspect raster metadata before selecting a population dataset.

[Skill guide](skills/world-population/SKILL.md) · [Tool reference](skills/world-population/references/REFERENCE.md) · [Dependencies](skills/world-population/requirements.txt) · [Back to index](#skill-index)

| Component | What it does | How it works |
| --- | --- | --- |
| [normalize_asset_path.py](skills/world-population/scripts/normalize_asset_path.py) | Normalize a relative resource path. | Strip surrounding whitespace and leading slashes, then reject an empty result, full HTTP or HTTPS URL, or parent-directory markers. |
| [fetch_catalog.py](skills/world-population/scripts/fetch_catalog.py) | Retrieve WorldPop REST catalog content. | Request the REST base URL without query parameters and decode JSON or retain the response under html. |
| [search_catalog.py](skills/world-population/scripts/search_catalog.py) | Search the configured WorldPop catalog. | Validate nonblank search text and pagination, request the REST search path with q, page, and page_size, and decode JSON or retain text. |
| [fetch_raster_metadata.py](skills/world-population/scripts/fetch_raster_metadata.py) | Retrieve content for a relative raster asset path. | Normalize the asset path, append it to the REST base URL, and request JSON or textual metadata. |


</details>




<a id=citation-verify></a>

<details>
<summary><strong>citation-verify</strong></summary><br>

- Verify bibliographic metadata and assess whether cited sources support specific claims. The guide uses a manual-first evidence protocol; no CLI package is bundled.

[Skill guide](skills/citation-verify/SKILL.md) · [Python helper reference](skills/citation-verify/references/REFERENCE.md) · [Dependencies](skills/citation-verify/requirements.txt) · [License](skills/citation-verify/LICENSE) · [Back to index](#-skill-index)

</details>

<a id=docx></a>

<details>
<summary><strong>docx</strong></summary><br>

- Create, read, and edit Word documents with docx-js, Pandoc, OOXML guidance, and native Word workflows for comments and tracked changes.

[Skill guide](skills/docx/SKILL.md) · [Python helper reference](skills/docx/references/REFERENCE.md) · [Dependencies](skills/docx/requirements.txt) · [License](skills/docx/LICENSE) · [Back to index](#-skill-index)

</details>

<a id=pptx></a>

<details>
<summary><strong>pptx</strong></summary><br>

- Create and inspect PowerPoint decks with pptxgenjs, markitdown, native PowerPoint or Impress editing, and rendered visual review.

[Skill guide](skills/pptx/SKILL.md) · [Python helper reference](skills/pptx/references/REFERENCE.md) · [Dependencies](skills/pptx/requirements.txt) · [License](skills/pptx/LICENSE) · [Back to index](#-skill-index)

</details>

<a id=statistical-analysis></a>

<details>
<summary><strong>statistical-analysis</strong></summary><br>

- Choose and report statistical analyses with assumption checks, effect sizes, power analysis, and Bayesian alternatives. Dependencies are listed in the bundle.

[Skill guide](skills/statistical-analysis/SKILL.md) · [Python helper reference](skills/statistical-analysis/references/REFERENCE.md) · [Dependencies](skills/statistical-analysis/requirements.txt) · [License](skills/statistical-analysis/LICENSE) · [Back to index](#-skill-index)

</details>

<a id=xlsx></a>

<details>
<summary><strong>xlsx</strong></summary><br>

- Create, inspect, and edit spreadsheets with openpyxl and pandas; recalculate in Excel or LibreOffice and review cached formula results.

[Skill guide](skills/xlsx/SKILL.md) · [Python helper reference](skills/xlsx/references/REFERENCE.md) · [Dependencies](skills/xlsx/requirements.txt) · [License](skills/xlsx/LICENSE) · [Back to index](#-skill-index)

</details>


### ⚖️ License

Skittles is open source and available under the MIT License.



[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

Copyright © 2026 [Terry D. Eppler](mailto:terryeppler@gmail.com).

