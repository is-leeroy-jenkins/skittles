# On-board — Tool reference

## Contents

- [Install and import](#install-and-import)
- [Backend and provider support](#backend-and-provider-support)
- [Application examples](#application-examples)
- [Provider continuation](#provider-continuation)
- [Tool contracts](#tool-contracts)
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
from onboard_tools import OpenAIWorkflow

workflow = OpenAIWorkflow( workspace='.' )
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
adapter = ProviderAdapter( tools, provider='claude' )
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

Read [contracts.json](../scripts/onboard_tools/contracts.json) for all twelve callable
operations, required fields, and defaults. Optional fields are omitted to use Python
defaults; do not send null where a schema expects a string, number, or boolean.
OpenAI/Grok strict mode is explicitly disabled to preserve optional fields.

## Public API

The source modules contain complete Google-style docstrings, including argument types, defaults, constraints, return values, and class attributes. The signatures below identify the public application interfaces.

### scripts/onboard.py

```python
def execute_shell( workspace: str, command: List[ str ], timeout: int = 30 ) -> Dict[ str, Any ]:
```

Execute an authorized local command.

### scripts/onboard_tools/adapters.py

**ProviderAdapter**: Wire-format adapter for a caller-owned agent loop.

```python
def __init__( self, tools: ToolSet, provider: str ) -> None:
```

Initialize provider state.

```python
def declarations( self, names: List[ str ] ) -> List[ Dict[ str, Any ] ]:
```

Declare selected tools.

```python
def execute( self, call: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]:
```

Execute one complete provider call.

### scripts/onboard_tools/browser.py

**BrowserTools**: Persistent browser control.

```python
def __init__( self ) -> None:
```

Initialize browser state.

```python
def open( self, url: str, headless: bool = True, timeout: int = 30 ) -> Dict[ str, Any ]:
```

Open or navigate the browser.

```python
def act( self, action: str, x: int = 0, y: int = 0, text: str = '', button: str = 'left', scroll_x: int = 0, scroll_y: int = 0, keys: Optional[ List[ str ] ] = None, path: Optional[ List[ List[ int ] ] ] = None, seconds: float = 1.0 ) -> Dict[ str, Any ]:
```

Perform a browser action.

```python
def close( self ) -> Dict[ str, Any ]:
```

Close the browser.

### scripts/onboard_tools/hosted.py

**HostedTools**: OpenAI-hosted tool backends.

```python
def __init__( self, workspace: str = '.' ) -> None:
```

Initialize hosted state.

```python
def create_client( self ) -> OpenAI:
```

Create the SDK client.

```python
def search_web( self, query: str, model: str, domains: Optional[ List[ str ] ] = None, city: str = '', country: str = '', context_size: str = 'medium' ) -> Dict[ str, Any ]:
```

Search the web.

```python
def create_store( self, name: str ) -> Dict[ str, Any ]:
```

Create a file-search store.

```python
def index_file( self, path: str, vector_store_id: str ) -> Dict[ str, Any ]:
```

Index an existing local file.

```python
def search_files( self, query: str, vector_store_id: str, max_results: int = 3 ) -> Dict[ str, Any ]:
```

Search indexed files.

```python
def interpret( self, task: str, model: str ) -> Dict[ str, Any ]:
```

Run hosted code interpretation.

```python
def download_file( self, container_id: str, file_id: str, path: str ) -> Dict[ str, Any ]:
```

Download an interpreter artifact.

```python
def generate_image( self, prompt: str, model: str, path: str, size: str = '1024x1024', background: str = 'auto' ) -> Dict[ str, Any ]:
```

Generate and save an image.

### scripts/onboard_tools/local.py

**ShellTools**: Local command execution.

```python
def __init__( self, workspace: str = '.' ) -> None:
```

Initialize local execution state.

```python
def execute( self, command: List[ str ], directory: str = '.', timeout: int = 30 ) -> Dict[ str, Any ]:
```

Execute a local command.

```python
def execute_python( self, code: str, directory: str = '.', timeout: int = 30 ) -> Dict[ str, Any ]:
```

Execute Python locally.

### scripts/onboard_tools/registry.py

**ToolSet**: Application-owned tool execution context.

```python
def __init__( self, workspace: str = '.' ) -> None:
```

Initialize a tool context.

```python
def execute( self, name: str, arguments: Dict[ str, Any ] ) -> Dict[ str, Any ]:
```

Execute a named tool.

```python
def close( self ) -> Dict[ str, Any ]:
```

Close tool resources.

### scripts/onboard_tools/workflow.py

**OpenAIWorkflow**: Bounded OpenAI Responses tool loop.

```python
def __init__( self, workspace: str = '.' ) -> None:
```

Initialize a workflow.

```python
def run( self, task: str, model: str, names: List[ str ], max_turns: int = 8 ) -> Dict[ str, Any ]:
```

Run the tool workflow.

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
