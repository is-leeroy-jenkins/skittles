# On-board — Tool reference

## Contents

- [Install and import](#install-and-import)
- [Backend and provider support](#backend-and-provider-support)
- [Application examples](#application-examples)
- [Provider continuation](#provider-continuation)
- [Tool contracts](#tool-contracts)
- [File functionality](#file-functionality)
- [Validation and verification](#validation-and-verification)
- [Public API](#public-api)
- [Official API references](#official-api-references)

## Install and import

Use Python 3.11 or later. Install requirements.txt with the application interpreter.
For browser work also run `python -m playwright install chromium`. No native desktop
controller is provided; computer-use operations control one local browser page.

Add the absolute `on-board/scripts` directory to PYTHONPATH or the application's
module search path. Import `onboard_tools`, not a generic `scripts.fetch` module.
Alternatively, run from the bundle directory and import `scripts.onboard`.
No provider call, command, browser launch, sample upload, or image generation occurs
on import or construction. There are no main guards or demo prompts in runtime code.

Set OPENAI_API_KEY before package import; restarting the owning process is the simplest
way to refresh configuration. The package's config.py reads the environment, and
HostedTools assigns that value in its constructor. ProviderAdapter needs no credentials:
the application owns its outer agent's client and authentication configuration.

Each context is serial and not thread-safe. Use a separate ToolSet per concurrent
workflow. The synchronous Playwright backend must run on its owning thread outside
an active asyncio loop; async applications should run the entire context in one
worker thread. Do not create the context on one thread and invoke it on another.

## Backend and provider support

| Capability | Execution backend | Provider adapter availability |
| --- | --- | --- |
| Web search, domain filtering, location hints | OpenAI web_search | OpenAI, Grok, Claude, Gemini custom functions |
| Vector-store creation, file indexing, file search | OpenAI Files and Vector Stores | All four custom-function adapters |
| Code interpretation and output-file download | OpenAI hosted Code Interpreter | All four custom-function adapters |
| PNG image generation | OpenAI GPT Image through Images API | All four custom-function adapters |
| Shell and Python | Local subprocess using host permissions | All four custom-function adapters |
| Browser control and screenshots | Local Playwright Chromium | All four custom-function adapters |

Provider names select the outer agent's declaration/result format, not a hosted backend.
OpenAI and Grok adapters target Responses API; Claude targets Messages API; Gemini
 targets Interactions API. Chat Completions and Gemini Generate Content formats are
not accepted by these adapters. No provider SDK besides openai is required for local
format adaptation. Your outer application installs its chosen provider SDK.

Explicit model arguments avoid frozen model catalogs. Select a currently supported
OpenAI model for hosted search/interpretation and a GPT Image model for images.
Native Grok/Claude/Gemini hosted tools are not implemented as interchangeable backends.
The provider adapter exposes these customized functions to those agents instead.

## Application examples

### Import and run local Python

```python
from onboard_tools import ToolSet

tools = ToolSet( workspace=r'C:\Users\terry\source\repos\my-app' )
try:
    result = tools.shell.execute_python( 'print(sum([1, 2, 3]))' )
    print( result[ 'exit_code' ], result[ 'stdout' ], result[ 'stderr' ] )
finally:
    tools.close( )
```

Shell commands are argument lists. On Windows invoke PowerShell explicitly when its
syntax is needed: `['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', 'Get-ChildItem']`.
The executable inherits the application's environment, including credentials; treat
code execution as trusted. A directory check does not confine subprocess filesystem
or network access. Timeout terminates the process group on POSIX and uses taskkill /T
on Windows; programs that deliberately detach require OS/container enforcement.

### Complete OpenAI workflow

```python
from onboard_tools import GptWorkflow

workflow = GptWorkflow( workspace='.' )
result = workflow.run(
    task='Compute the sum of the first 100 integers using local Python.',
    model='YOUR_SUPPORTED_OPENAI_MODEL',
    names=[ 'execute_python' ],
    max_turns=4,
)
print( result[ 'status' ], result[ 'text' ] )
```

The task requests real work and is supplied by the application. `run` bounds model
requests, returns status='turn_limit' if more calls are requested than permitted,
retains full response output (including reasoning), disables SDK retries, and closes
its resources in a finally block. It does not stream token deltas. Hosted interpreter
results retain code/log output, and search results retain citations in response.output.
Use a new workflow for each independent task.

### File indexing and search

Create a store once with `tools.hosted.create_store(name)`. Retain its id and pass it
with a workspace file to `tools.hosted.index_file(path, vector_store_id)`. Inspect the
returned completed flag and index.status before searching with
`tools.hosted.search_files(query, vector_store_id, max_results=3)`.

Uploads/indexing are explicit remote writes. Indexing failure returns the uploaded
file_id and vector_store_id for inspection; do not blindly upload again. The
application owns resource retention and eventual deletion using OpenAI Files and
Vector Stores APIs. The bundle does not silently delete user resources.

### Images and interpreter artifacts

`tools.hosted.generate_image(prompt, model, path)` writes one PNG and returns its
absolute local path. Existing files are never replaced. The return value is metadata;
attach that local file explicitly to the calling agent if visual inspection is needed.

`tools.hosted.interpret(task, model)` returns text and the complete Responses object.
Read container_file_citation annotations for container_id/file_id, then call
`tools.hosted.download_file(container_id, file_id, path)` before the container expires.
The current interpreter interface accepts a task, not input-file attachments. Use the
local Python backend when the task requires existing local files, or explicitly add
provider input-file support in your application.

## Provider continuation

```python
from onboard_tools import ToolSet, ProviderAdapter

tools = ToolSet( workspace='.' )
adapter = AiAdapter( tools, provider='claude' )
declarations = adapter.declarations( [ 'execute_python' ] )
```

Supply declarations as the outer request's tools. Convert complete SDK tool calls to
JSON-compatible dictionaries (for Pydantic SDK objects, use model_dump(mode='json')).
Call `adapter.execute(call)` for each complete call. Append every returned item, not
only the first: Grok screenshots additionally produce a user image message.
Use only explicitly authorized tool names. Adapter dispatch rejects undeclared tools.
For an identical completed call ID and arguments it returns the cached result instead
of repeating execution; a reused ID with different arguments is rejected. This cache
is in-memory for the adapter lifetime, not durable idempotency across restarts.
Do not execute streaming argument fragments. Do not parallelize a single adapter.

| Provider API | Call item | Follow-up results |
| --- | --- | --- |
| OpenAI Responses | output item type=function_call, call_id, name, arguments | input receives function_call_output; preserve previous response output or continue by response ID |
| Grok Responses | output item type=function_call, call_id, name, arguments | Same correlation pattern; screenshots append a user image item |
| Claude Messages | content block type=tool_use, id, name, input | Add all tool_result blocks to one user message after the original assistant message |
| Gemini Interactions | step type=function_call, id, name, arguments | input receives function_result steps; retain prior interaction through previous_interaction_id or full history |

The adapters do not reconstruct conversation history. Preserve reasoning items,
Gemini thought signatures, assistant tool calls, and all pending tool results using
the provider's documented continuation mechanism. Handle each pending call exactly
once. Tool execution errors become correlated error results without raw exception text.

Browser screenshot results are encoded as native image content for OpenAI, Claude,
and Gemini. Grok receives textual tool-result metadata plus a separate user image item.
Use a vision-capable calling model. The raw BrowserTools.act result includes
image_base64 for applications that manage vision inputs themselves.

## Tool contracts

Read [contracts.json](../scripts/tools/contracts.json) for all twelve callable
operations, required fields, and defaults. Optional fields are omitted to use Python
defaults; do not send null where a schema expects a string, number, or boolean.
OpenAI/Grok strict mode is explicitly disabled to preserve optional fields.

## File functionality

| File | Purpose | Complete functionality |
| --- | --- | --- |
| [scripts/onboard.py](../scripts/onboard.py) | Bundle-directory entry point and public exports. | execute_shell validates the required workspace with throw_if and delegates command execution; exports all application-facing classes. |
| [scripts/onboard_tools/__init__.py](../scripts/onboard_tools/__init__.py) | Unique application import namespace. | Exports OpenAIWorkflow, ToolSet, ProviderAdapter, HostedTools, ShellTools, BrowserTools, and Error without executing tools. |
| [scripts/onboard_tools/config.py](../scripts/onboard_tools/config.py) | Environment configuration. | Exposes OPENAI_API_KEY from the OS environment; HostedTools assigns it in its constructor. No credential arguments are added. |
| [scripts/onboard_tools/errors.py](../scripts/onboard_tools/errors.py) | Required-argument guards and contextual logging. | throw_if rejects missing/blank/empty required values; Error retains the original category across wrapping; Logger records module/class/method context without raw provider messages. |
| [scripts/onboard_tools/hosted.py](../scripts/onboard_tools/hosted.py) | Hosted search, indexing, interpretation, and artifacts. | Provides lazy client creation, web search with domain/location/context options, store creation, file upload/indexing, chunk search, hosted code interpretation, container-file downloads, and PNG generation. |
| [scripts/onboard_tools/local.py](../scripts/onboard_tools/local.py) | Local command and Python execution. | Runs executable argument lists without implicit shell expansion, selects workspace working directories, returns stdout/stderr/exit status, and handles Windows/POSIX timeout termination. |
| [scripts/onboard_tools/browser.py](../scripts/onboard_tools/browser.py) | Persistent browser control. | Opens/reuses Chromium; supports click, double-click, move, scroll, type, keypress, drag, wait, and viewport screenshots; releases resources after normal use or partial startup. |
| [scripts/onboard_tools/registry.py](../scripts/onboard_tools/registry.py) | Shared dispatch and cleanup. | Loads packaged contracts, binds all twelve tool operations, dispatches argument dictionaries, and closes browser/SDK resources even when browser cleanup fails. |
| [scripts/onboard_tools/adapters.py](../scripts/onboard_tools/adapters.py) | Four provider declaration/result adapters. | Formats OpenAI/Grok Responses, Claude Messages, and Gemini Interactions declarations; handles call IDs, JSON arguments, declared-tool restrictions, cached replay, native screenshot payloads, and correlated errors. |
| [scripts/onboard_tools/workflow.py](../scripts/onboard_tools/workflow.py) | Complete bounded OpenAI workflow. | Retains complete response history, dispatches requested calls, reports provider status or turn_limit, and closes owned resources in finally. |
| [scripts/onboard_tools/contracts.json](../scripts/onboard_tools/contracts.json) | Tool declaration contracts. | Defines the twelve tool names, descriptions, required fields, optional defaults, supported values, and parameter shapes used by adapters. |
| [agents/openai.yaml](../agents/openai.yaml) | Discovery metadata. | Provides the skill display name, short description, and example activation prompt. |
| [requirements.txt](../requirements.txt) | Runtime dependencies. | Installs the OpenAI SDK and Playwright; Chromium installation is separate. |
| [SKILL.md](../SKILL.md) | Agent workflow instructions. | Documents discovery, tool selection, execution, recovery, and application/runtime constraints. |
| [references/REFERENCE.md](../references/REFERENCE.md) | Complete application reference. | Documents installation, backend/provider differences, examples, every module and public interface, testing, and API sources. |
| [LICENSE](../LICENSE) | Standalone bundle licensing. | Includes the MIT license so the bundle remains independently distributable. |

## Validation and verification

Use `throw_if` alone for required-value guards. It rejects None, whitespace-only strings,
and empty lists, tuples, dictionaries, or sets; it preserves zero and False. It does not
perform general type validation or convert values. Required typed application arguments
are stored directly. Operation-specific numeric bounds, domain/action choices, workspace
file boundaries, collection shapes, and decoded provider protocol structures retain their
separate constraints. Do not add a repeated primitive isinstance/TypeError block after a
required-value guard. Constructors remain exempt from throw_if validation.

Python modules use the repository banner with Assembly, actual Filename, Author,
Created/Last Modified fields, full copyright/license text, contact information, and a
summary covering that file's functionality. Class and method docstrings document their
actual attributes, arguments, defaults, return values, and errors.

From the repository root, run:

```powershell
python -m pip install -r tests/requirements.txt
python -B -m coverage run --source=on-board/scripts -m unittest discover -s tests -v
python -m coverage report --fail-under=100
```

All ten On-board Python modules have 100% statement coverage. Tests exercise the package
exports and bundle entry point, lazy credential/client setup, hosted request serialization,
resource creation/index success and partial failure, retrieval and artifact handling,
required-value guards, contextual logging failures, every browser action, navigation and
startup failure, normal/error cleanup, subprocess exit codes and both timeout branches,
all four provider adapters, malformed calls, replay protection, and complete/bounded
OpenAI model-tool loops. Test fixtures use real SDK serialization and offline responses;
this does not establish live service acceptance or every possible input combination.

For a real browser integration check, install the runtime/browser and opt in:

```powershell
python -m pip install -r on-board/requirements.txt
python -m playwright install chromium
$env:ONBOARD_BROWSER_TESTS = '1'
python -B -m unittest discover -s tests -p test_onboard_browser.py -v
Remove-Item Env:ONBOARD_BROWSER_TESTS
```

The main CI matrix runs tests and the coverage gate on Python 3.11/3.13 on Linux and
Windows. The separate browser job installs Chromium and executes actual navigation,
typing, clicking, screenshot capture, and cleanup. The real-browser check is skipped in
an offline environment unless explicitly enabled. The coverage suite exercises those
browser operations against controlled Playwright substitutes without downloading a browser.

## Public API

The following documentation covers every function, constructor, method, and class in the
Python bundle. Tool argument schemas are also available in contracts.json. Exception
handlers add module, class, and method context and omit raw provider error messages.

### scripts/onboard.py

execute_shell validates the required workspace with throw_if and delegates command execution; exports all application-facing classes.

```python
def execute_shell( workspace: str, command: List[ str ], timeout: int = 30 ) -> Dict[ str, Any ]:
```

Execute an authorized local command.

Purpose:
    Supply an importable entry point when running from the bundle directory.

Args:
    workspace (str): Required working-directory root.
    command (List[str]): Required executable and literal arguments.
    timeout (int): Maximum seconds from 1 through 300; defaults to 30.

Returns:
    Dict[str, Any]: Exit code, stdout, stderr, timeout state, and working directory.

Raises:
    Error: If validation or process execution fails.

### scripts/onboard_tools/__init__.py

Exports OpenAIWorkflow, ToolSet, ProviderAdapter, HostedTools, ShellTools, BrowserTools, and Error without executing tools.

### scripts/onboard_tools/config.py

Exposes OPENAI_API_KEY from the OS environment; HostedTools assigns it in its constructor. No credential arguments are added.

### scripts/onboard_tools/errors.py

throw_if rejects missing/blank/empty required values; Error retains the original category across wrapping; Logger records module/class/method context without raw provider messages.

```python
def throw_if( name: str, value: object ) -> None:
```

Validate that a required argument has a usable value.

Purpose:
    Reject missing values before execution.

Args:
    name (str): Argument name.
    value (object): Candidate argument.

Returns:
    None: Complete validation without changing the value.

Raises:
    ValueError: If the value is missing, blank, or an empty collection.

#### Error

Contextual operation failure.

Purpose:
    Retain the error category without exposing provider messages or credentials.

Attributes:
    module (str): Originating module.
    cause (str): Originating class.
    method (str): Originating method signature.
    category (str): Original exception class name.

```python
def __init__( self, error: Exception ) -> None:
```

Initialize an error.

Purpose:
    Store exception classification without copying raw request details.

Args:
    error (Exception): Original failure.

Returns:
    None: Initialize exception state.

#### Logger

Application-controlled error logger.

Purpose:
    Emit operation context without installing handlers or logging input data.

Attributes:
    logger (logging.Logger): Named application logger.

```python
def __init__( self ) -> None:
```

Initialize logging.

Purpose:
    Reuse the application's logging configuration.

Returns:
    None: Initialize the logger reference.

```python
def write( self, exception: Error ) -> None:
```

Log an operation failure.

Purpose:
    Record only nonsecret exception context.

Args:
    exception (Error): Contextual failure.

Returns:
    None: Emit a log record.

Raises:
    Error: If the logger cannot record the operation context.

### scripts/onboard_tools/hosted.py

Provides lazy client creation, web search with domain/location/context options, store creation, file upload/indexing, chunk search, hosted code interpretation, container-file downloads, and PNG generation.

#### HostedTools

OpenAI-hosted tool backends.

Purpose:
    Execute hosted operations independently of the calling agent provider.

Attributes:
    workspace (Path): Local file boundary for uploads and generated artifacts.
    api_key (str): OpenAI credential obtained through config.py.
    client (Optional[OpenAI]): Lazily constructed SDK client.
    request (Dict[str, Any]): Latest provider request.
    response (Any): Latest typed SDK response.
    query (str): Search question or interpreter task.
    model (str): Explicitly selected model identifier.
    domains (List[str]): Web-search domain restrictions.
    city (str): Optional approximate search location.
    country (str): Optional two-letter search country.
    context_size (str): Web-search context size.
    store_name (str): Vector-store display name.
    vector_store_id (str): Existing vector store to query or index.
    file_path (Path): Local upload or output path.
    file_id (str): Uploaded or container file identifier.
    container_id (str): Code-interpreter container identifier.
    max_results (int): File-search result limit.
    prompt (str): Image-generation instruction.
    size (str): Image dimensions.
    background (str): Image background choice.
    tool (Dict[str, Any]): Hosted tool configuration.
    upload (Optional[BinaryIO]): Open upload stream during indexing.
    image_bytes (bytes): Decoded image data before writing a new file.

```python
def __init__( self, workspace: str = '.' ) -> None:
```

Initialize hosted state.

Purpose:
    Read configuration without constructing a client or contacting a service.

Args:
    workspace (str): Root for local file operations; defaults to the current directory.

Returns:
    None: Initialize instance members.

```python
def create_client( self ) -> OpenAI:
```

Create the SDK client.

Purpose:
    Initialize the configured client once with bounded transport timeouts.

Returns:
    OpenAI: Reusable OpenAI client.

Raises:
    Error: If validation, provider execution, or local file handling fails.

```python
def search_web( self, query: str, model: str, domains: Optional[ List[ str ] ] = None, city: str = '', country: str = '', context_size: str = 'medium' ) -> Dict[ str, Any ]:
```

Search the web.

Purpose:
    Return generated text and complete source/citation records from OpenAI web search.

Args:
    query (str): Required nonblank search question.
    model (str): Required Responses model supporting web search.
    domains (Optional[List[str]]): Up to 100 domain names; None omits filtering.
    city (str): Optional approximate city; defaults to an empty string.
    country (str): Optional uppercase two-letter country code.
    context_size (str): low, medium, or high; defaults to medium.

Returns:
    Dict[str, Any]: text plus the full JSON-compatible response under response.

Raises:
    Error: If validation, provider execution, or local file handling fails.

```python
def create_store( self, name: str ) -> Dict[ str, Any ]:
```

Create a file-search store.

Purpose:
    Create one named vector store without uploading sample content.

Args:
    name (str): Required nonblank vector-store display name.

Returns:
    Dict[str, Any]: Created vector-store metadata.

Raises:
    Error: If validation, provider execution, or local file handling fails.

```python
def index_file( self, path: str, vector_store_id: str ) -> Dict[ str, Any ]:
```

Index an existing local file.

Purpose:
    Upload a file within the workspace and attach it to an existing vector store.

Args:
    path (str): Required workspace-relative file path.
    vector_store_id (str): Required existing OpenAI vector-store ID.

Returns:
    Dict[str, Any]: file_id, vector_store_id, completed, and index metadata on success.
        If indexing fails after upload, return completed=False and a safe error message
        while retaining resource IDs for inspection and retry.

Raises:
    Error: If validation, provider execution, or local file handling fails.

```python
def search_files( self, query: str, vector_store_id: str, max_results: int = 3 ) -> Dict[ str, Any ]:
```

Search indexed files.

Purpose:
    Retrieve actual matching file chunks without starting a second agent.

Args:
    query (str): Required nonblank search text.
    vector_store_id (str): Required existing vector-store ID.
    max_results (int): Integer from 1 through 50; defaults to 3.

Returns:
    Dict[str, Any]: Search matches, scores, file IDs, and content.

Raises:
    Error: If validation, provider execution, or local file handling fails.

```python
def interpret( self, task: str, model: str ) -> Dict[ str, Any ]:
```

Run hosted code interpretation.

Purpose:
    Execute a task through OpenAI Code Interpreter and retain code, logs, and file citations.

Args:
    task (str): Required task for the interpreter.
    model (str): Required Responses model supporting Code Interpreter.

Returns:
    Dict[str, Any]: Generated text and full response including container/file identifiers.

Raises:
    Error: If validation, provider execution, or local file handling fails.

```python
def download_file( self, container_id: str, file_id: str, path: str ) -> Dict[ str, Any ]:
```

Download an interpreter artifact.

Purpose:
    Save an explicitly selected container file without replacing an existing local file.

Args:
    container_id (str): Required container ID returned by Code Interpreter.
    file_id (str): Required container file ID.
    path (str): Required output path within the workspace.

Returns:
    Dict[str, Any]: Absolute saved path and byte count.

Raises:
    Error: If validation, provider execution, or local file handling fails.

```python
def generate_image( self, prompt: str, model: str, path: str, size: str = '1024x1024', background: str = 'auto' ) -> Dict[ str, Any ]:
```

Generate and save an image.

Purpose:
    Use an OpenAI GPT Image model and save one PNG inside the workspace.

Args:
    prompt (str): Required image-generation instruction.
    model (str): Required GPT Image model supporting PNG output.
    path (str): Required new PNG output path inside the workspace.
    size (str): auto, 1024x1024, 1536x1024, or 1024x1536.
    background (str): auto, opaque, or transparent.

Returns:
    Dict[str, Any]: Saved path, MIME type, byte count, and model.

Raises:
    Error: If validation, provider execution, or local file handling fails.

### scripts/onboard_tools/local.py

Runs executable argument lists without implicit shell expansion, selects workspace working directories, returns stdout/stderr/exit status, and handles Windows/POSIX timeout termination.

#### ShellTools

Local command execution.

Purpose:
    Run authorized commands with bounded duration and an explicit working directory.

Attributes:
    workspace (Path): Root for selecting working directories.
    command (List[str]): Program and literal arguments; shell expansion is disabled.
    directory (Path): Resolved working directory.
    timeout (int): Maximum execution duration in seconds.
    code (str): Python source for the local Python interpreter.
    process (Any): Most recent subprocess handle.
    stdout (str): Captured standard output.
    stderr (str): Captured standard error.

```python
def __init__( self, workspace: str = '.' ) -> None:
```

Initialize local execution state.

Purpose:
    Store the workspace without executing commands.

Args:
    workspace (str): Root for working directories; defaults to the current directory.

Returns:
    None: Initialize instance state.

```python
def execute( self, command: List[ str ], directory: str = '.', timeout: int = 30 ) -> Dict[ str, Any ]:
```

Execute a local command.

Purpose:
    Capture stdout and stderr, preserve nonzero exit codes, and terminate the process tree after a timeout.

Args:
    command (List[str]): Required executable and arguments; no implicit shell.
    directory (str): Working directory inside the workspace; defaults to its root.
    timeout (int): Integer duration from 1 through 300 seconds; defaults to 30.

Returns:
    Dict[str, Any]: exit_code, stdout, stderr, timed_out, and working_directory.

Raises:
    Error: If argument constraints, process startup, execution, or timeout cleanup fail.

```python
def execute_python( self, code: str, directory: str = '.', timeout: int = 30 ) -> Dict[ str, Any ]:
```

Execute Python locally.

Purpose:
    Use this application interpreter in a fresh isolated process, without invoking a hosted model.

Args:
    code (str): Required nonblank Python source.
    directory (str): Workspace-relative working directory.
    timeout (int): Integer duration from 1 through 300 seconds; defaults to 30.

Returns:
    Dict[str, Any]: The command execution result.

Raises:
    Error: If argument constraints, process startup, execution, or timeout cleanup fail.

### scripts/onboard_tools/browser.py

Opens/reuses Chromium; supports click, double-click, move, scroll, type, keypress, drag, wait, and viewport screenshots; releases resources after normal use or partial startup.

#### BrowserTools

Persistent browser control.

Purpose:
    Reuse a single Chromium page and close it explicitly after each workflow.

Attributes:
    playwright (Any): Playwright runtime or None before opening.
    browser (Any): Chromium browser or None before opening.
    page (Any): Current page or None before opening.
    url (str): Requested navigation URL.
    headless (bool): Whether Chromium runs without a visible window.
    timeout (int): Navigation duration in seconds.
    action (str): Selected browser action.
    x (int): Horizontal viewport coordinate.
    y (int): Vertical viewport coordinate.
    scroll_x (int): Horizontal scroll distance.
    scroll_y (int): Vertical scroll distance.
    text (str): Text to type.
    button (str): Selected mouse button.
    keys (List[str]): Playwright keyboard key names.
    path (List[List[int]]): Drag coordinates.
    seconds (float): Bounded wait duration.

```python
def __init__( self ) -> None:
```

Initialize browser state.

Purpose:
    Defer starting Playwright and Chromium until open is called.

Returns:
    None: Initialize instance members.

```python
def open( self, url: str, headless: bool = True, timeout: int = 30 ) -> Dict[ str, Any ]:
```

Open or navigate the browser.

Purpose:
    Open Chromium on demand and navigate to an explicitly requested HTTP or HTTPS URL.

Args:
    url (str): Required absolute HTTP(S) URL without user information.
    headless (bool): Whether the initial browser is headless; defaults to True.
    timeout (int): Navigation duration from 1 through 120 seconds; defaults to 30.

Returns:
    Dict[str, Any]: Final URL, title, and viewport dimensions.

Raises:
    Error: If navigation, action constraints, browser startup, or resource cleanup fail.

```python
def act( self, action: str, x: int = 0, y: int = 0, text: str = '', button: str = 'left', scroll_x: int = 0, scroll_y: int = 0, keys: Optional[ List[ str ] ] = None, path: Optional[ List[ List[ int ] ] ] = None, seconds: float = 1.0 ) -> Dict[ str, Any ]:
```

Perform a browser action.

Purpose:
    Run a validated action and return metadata or a base64 PNG screenshot.

Args:
    action (str): click, double_click, move, scroll, type, keypress, drag, wait, or screenshot.
    x (int): Nonnegative viewport X for pointer actions.
    y (int): Nonnegative viewport Y for pointer actions.
    text (str): Text for type; defaults to an empty string.
    button (str): left, middle, or right; defaults to left.
    scroll_x (int): Horizontal wheel distance; defaults to 0.
    scroll_y (int): Vertical wheel distance; defaults to 0.
    keys (Optional[List[str]]): Playwright key names for keypress.
    path (Optional[List[List[int]]]): At least two [x,y] points for drag.
    seconds (float): Finite wait duration from 0 through 10; defaults to 1.0.

Returns:
    Dict[str, Any]: Action and URL; screenshots additionally contain mime_type and image_base64.

Raises:
    Error: If navigation, action constraints, browser startup, or resource cleanup fail.

```python
def close( self ) -> Dict[ str, Any ]:
```

Close the browser.

Purpose:
    Release Chromium and Playwright even if closing the browser fails.

Returns:
    Dict[str, Any]: Confirmation that browser resources were released.

Raises:
    Error: If navigation, action constraints, browser startup, or resource cleanup fail.

### scripts/onboard_tools/registry.py

Loads packaged contracts, binds all twelve tool operations, dispatches argument dictionaries, and closes browser/SDK resources even when browser cleanup fails.

#### ToolSet

Application-owned tool execution context.

Purpose:
    Retain hosted, local, and browser state under one explicit dispatch table.

Attributes:
    hosted (HostedTools): OpenAI hosted backends.
    shell (ShellTools): Local subprocess operations.
    browser (BrowserTools): Persistent local browser.
    contracts (Dict[str, Any]): Packaged function descriptions and JSON schemas.
    operations (Dict[str, Callable]): Explicitly permitted callable implementations.
    name (str): Current tool name.
    arguments (Dict[str, Any]): Current tool arguments.

```python
def __init__( self, workspace: str = '.' ) -> None:
```

Initialize a tool context.

Purpose:
    Load contracts and instantiate backends without executing tools or requests.

Args:
    workspace (str): Local file and working-directory root; defaults to current directory.

Returns:
    None: Initialize tool state.

```python
def execute( self, name: str, arguments: Dict[ str, Any ] ) -> Dict[ str, Any ]:
```

Execute a named tool.

Purpose:
    Dispatch only registered operations; each operation validates its public arguments.

Args:
    name (str): Required registered tool name.
    arguments (Dict[str, Any]): Required keyword mapping; an empty mapping is valid for browser_close.

Returns:
    Dict[str, Any]: Operation result.

Raises:
    Error: If operation lookup, dispatch arguments, tool execution, or resource cleanup fail.

```python
def close( self ) -> Dict[ str, Any ]:
```

Close tool resources.

Purpose:
    Release browser and SDK resources when the owning workflow ends.

Returns:
    Dict[str, Any]: Confirmation of cleanup.

Raises:
    Error: If operation lookup, dispatch arguments, tool execution, or resource cleanup fail.

### scripts/onboard_tools/adapters.py

Formats OpenAI/Grok Responses, Claude Messages, and Gemini Interactions declarations; handles call IDs, JSON arguments, declared-tool restrictions, cached replay, native screenshot payloads, and correlated errors.

#### ProviderAdapter

Wire-format adapter for a caller-owned agent loop.

Purpose:
    Expose selected tools, execute complete calls, and preserve provider call IDs.

Attributes:
    tools (ToolSet): Application-owned execution context.
    provider (str): openai, grok, claude, or gemini.
    names (List[str]): Tools explicitly exposed to this adapter.
    call (Dict[str, Any]): Most recent complete wire-format call.
    call_id (str): Provider call correlation identifier.
    name (str): Requested function name.
    arguments (Dict[str, Any]): Decoded function arguments.
    result (Dict[str, Any]): Latest shared-tool result.
    completed (Dict[str, Any]): Cached results and argument fingerprints by call ID.

```python
def __init__( self, tools: ToolSet, provider: str ) -> None:
```

Initialize provider state.

Purpose:
    Store the application context without constructing provider clients.

Args:
    tools (ToolSet): Existing shared execution context.
    provider (str): openai, grok, claude, or gemini; selects documented API format.

Returns:
    None: Initialize adapter state.

```python
def declarations( self, names: List[ str ] ) -> List[ Dict[ str, Any ] ]:
```

Declare selected tools.

Purpose:
    Build the provider wire format and restrict dispatch to the explicitly selected names.

Args:
    names (List[str]): Required nonempty list of registered tool names; omit capabilities not authorized for the workflow.

Returns:
    List[Dict[str, Any]]: Native function declarations for the selected provider API.

Raises:
    Error: If declarations, call structure, correlation IDs, JSON decoding, or result formatting fail.

```python
def execute( self, call: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]:
```

Execute one complete provider call.

Purpose:
    Decode arguments, enforce exposed tools, execute once per call ID, and format the result.

Args:
    call (Dict[str, Any]): Complete JSON-compatible function_call item, Claude tool_use block, or Gemini function_call step; convert typed SDK items with model_dump(mode="json").

Returns:
    List[Dict[str, Any]]: Provider result items; append all items to the appropriate follow-up input.

Raises:
    Error: If declarations, call structure, correlation IDs, JSON decoding, or result formatting fail.

### scripts/onboard_tools/workflow.py

Retains complete response history, dispatches requested calls, reports provider status or turn_limit, and closes owned resources in finally.

#### OpenAIWorkflow

Bounded OpenAI Responses tool loop.

Purpose:
    Run explicitly selected tools and retain full model output between turns.

Attributes:
    tools (ToolSet): Owned tool execution context.
    adapter (ProviderAdapter): OpenAI declaration and result adapter.
    task (str): User task.
    model (str): Caller-selected OpenAI model.
    names (List[str]): Explicit tool exposure list.
    max_turns (int): Maximum model requests.
    history (List[Dict[str, Any]]): Full response output and correlated tool results.
    request (Dict[str, Any]): Current Responses API request.
    response (Any): Latest typed SDK response.

```python
def __init__( self, workspace: str = '.' ) -> None:
```

Initialize a workflow.

Purpose:
    Create local state without executing a model request or tool.

Args:
    workspace (str): Local workspace; defaults to current directory.

Returns:
    None: Initialize workflow members.

```python
def run( self, task: str, model: str, names: List[ str ], max_turns: int = 8 ) -> Dict[ str, Any ]:
```

Run the tool workflow.

Purpose:
    Preserve complete response items, process every function call, and close owned resources.

Args:
    task (str): Required nonblank task.
    model (str): Required Responses model supporting function calling.
    names (List[str]): Required explicit list of tools available to this task.
    max_turns (int): Maximum model requests from 1 through 32; defaults to 8.

Returns:
    Dict[str, Any]: text, status, complete response, and turns. Return status=turn_limit
        and empty text if the model requests further calls after max_turns requests.

Raises:
    Error: If required arguments, turn limits, model requests, dispatch, or resource cleanup fail.

## Official API references

Implementation checked against provider documentation and OpenAI Python SDK 2.54.0.

- [OpenAI function calling](https://developers.openai.com/api/docs/guides/function-calling)
- [OpenAI web search](https://developers.openai.com/api/docs/guides/tools-web-search)
- [OpenAI file search](https://developers.openai.com/api/docs/guides/tools-file-search)
- [OpenAI Code Interpreter](https://developers.openai.com/api/docs/guides/tools-code-interpreter)
- [OpenAI image generation](https://developers.openai.com/api/docs/guides/image-generation)
- [Grok function calling](https://docs.x.ai/docs/guides/function-calling)
- [Claude tool definitions](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools)
- [Gemini function calling](https://ai.google.dev/gemini-api/docs/function-calling)
- [Playwright Python](https://playwright.dev/python/docs/intro)


## Source files

- `scripts/onboard.py`
- `scripts/onboard_tools/__init__.py`
- `scripts/tools/__init__.py`
- `scripts/tools/browser.py`
- `scripts/tools/config.py`
- `scripts/tools/errors.py`
- `scripts/tools/hosted.py`
- `scripts/tools/local.py`
- `scripts/tools/providers.py`
- `scripts/tools/registry.py`
- `scripts/tools/workflow.py`
