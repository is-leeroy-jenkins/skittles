"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                test_onboard.py
      Author:                  Terry D. Eppler
      Created:                 12-16-2026

      Last Modified By:        Terry D. Eppler
      Last Modified On:        12-17-2026
  ******************************************************************************************
  <copyright file='test_onboard.py' company='Terry D. Eppler'>

         On-board provides reusable tools for application and agent workflows.
         Copyright ©  2026  Terry Eppler

     Permission is hereby granted, free of charge, to any person obtaining a copy
     of this software and associated documentation files (the “Software”),
     to deal in the Software without restriction,
     including without limitation the rights to use,
     copy, modify, merge, publish, distribute, sublicense,
     and/or sell copies of the Software,
     and to permit persons to whom the Software is furnished to do so,
     subject to the following conditions:

     The above copyright notice and this permission notice shall be included in all
     copies or substantial portions of the Software.

     THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
     INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
     FITNESS FOR A PARTICULAR PURPOSE AND NON-INFRINGEMENT.
     IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
     DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,
     ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
     DEALINGS IN THE SOFTWARE.

     You can contact me at:  terryeppler@gmail.com or eppler.terry@epa.gov

  </copyright>
  <summary>
    test_onboard.py — On-board callable-tool regression tests.

    Purpose:
        Verify imports, contracts, provider mapping, replay handling, redaction, hosted SDK
        request serialization, artifact handling, command execution, workflow cleanup, required
        guards, platform timeout paths, repository headers, and public documentation.
  </summary>
  ******************************************************************************************

"""
import base64
import inspect
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
import httpx
from openai import OpenAI

ROOT = Path( __file__ ).resolve( ).parents[ 1 ]
PACKAGE = ROOT / 'skills/on-board/scripts'
sys.path.insert( 0, str( PACKAGE ) )
from onboard_tools import BrowserTools, Error, HostedTools, OpenAIWorkflow, ProviderAdapter, ShellTools, ToolSet
from onboard_tools import config as cfg


class OnBoardTests( unittest.TestCase ):
    """Exercise callable tools and complete provider call/result cycles."""

    def test_import_without_execution( self ) -> None:
        """Purpose: Import and construct tools without network requests or subprocesses."""
        script = "from unittest.mock import patch; import sys; sys.path.insert(0, sys.argv[1]);\nwith patch('subprocess.Popen', side_effect=AssertionError('process')), patch('httpx.Client.send', side_effect=AssertionError('network')):\n import tools\n tools.ToolSet()\n"
        result = subprocess.run( [ sys.executable, '-B', '-c', script, str( PACKAGE ) ], capture_output=True, text=True, timeout=30 )
        self.assertEqual( result.returncode, 0, result.stderr )

    def test_contract_signatures( self ) -> None:
        """Purpose: Keep every tool schema aligned with its actual public interface."""
        tools = ToolSet( )
        self.assertEqual( set( tools.operations ), set( tools.contracts ) )
        for name, operation in tools.operations.items( ):
            with self.subTest( tool=name ):
                schema = tools.contracts[ name ][ 'parameters' ]
                signature = inspect.signature( operation )
                self.assertEqual( set( signature.parameters ), set( schema[ 'properties' ] ) )
                required = { key for key, value in signature.parameters.items( ) if value.default is inspect.Parameter.empty }
                self.assertEqual( required, set( schema[ 'required' ] ) )
                for key, value in signature.parameters.items( ):
                    if value.default is not inspect.Parameter.empty and value.default is not None:
                        self.assertEqual( value.default, schema[ 'properties' ][ key ][ 'default' ] )
        tools.close( )

    def test_local_execution_and_timeout( self ) -> None:
        """Purpose: Preserve nonzero exit codes, separate output, and stop timed-out processes."""
        shell = ShellTools( )
        result = shell.execute_python( 'import sys; print("out"); print("err", file=sys.stderr); sys.exit(7)' )
        self.assertEqual( result[ 'exit_code' ], 7 )
        self.assertEqual( result[ 'stdout' ].strip( ), 'out' )
        self.assertEqual( result[ 'stderr' ].strip( ), 'err' )
        result = shell.execute_python( 'import time; print("start", flush=True); time.sleep(30)', timeout=1 )
        self.assertTrue( result[ 'timed_out' ] )
        self.assertIn( 'start', result[ 'stdout' ] )
        for arguments in ( { 'command': [ sys.executable ], 'timeout': True }, { 'command': 'echo invalid' }, { 'command': [ sys.executable ], 'directory': '..' } ):
            with self.subTest( arguments=arguments ), self.assertRaises( Error ):
                shell.execute( **arguments )

    def test_provider_formats_and_replay( self ) -> None:
        """Purpose: Correlate each provider's calls and avoid repeating completed side effects."""
        for provider in ( 'openai', 'grok', 'claude', 'gemini' ):
            with self.subTest( provider=provider ):
                tools = ToolSet( )
                operation = Mock( return_value={ 'stdout': '6' } )
                tools.operations[ 'execute_python' ] = operation
                adapter = ProviderAdapter( tools, provider )
                definitions = adapter.declarations( [ 'execute_python' ] )
                self.assertIn( 'input_schema' if provider == 'claude' else 'parameters', definitions[ 0 ] )
                call = { 'type': 'tool_use' if provider == 'claude' else 'function_call', 'name': 'execute_python', 'id': 'c', 'call_id': 'c', 'input': { 'code': 'print(6)' }, 'arguments': '{"code":"print(6)"}' }
                result = adapter.execute( call )
                self.assertEqual( result, adapter.execute( call ) )
                operation.assert_called_once_with( code='print(6)' )
                self.assertEqual( result[ 0 ][ 'tool_use_id' if provider == 'claude' else 'call_id' ], 'c' )
                call[ 'input' if provider == 'claude' else 'arguments' ] = { 'code': 'print(9)' }
                with self.assertRaises( Error ):
                    adapter.execute( call )
                call[ 'name' ] = 'execute_shell'
                with self.assertRaises( Error ):
                    adapter.execute( call )
                tools.close( )

    def test_screenshot_provider_outputs( self ) -> None:
        """Purpose: Return screenshots as vision content in each supported provider format."""
        for provider in ( 'openai', 'grok', 'claude', 'gemini' ):
            tools = ToolSet( )
            tools.operations[ 'browser_action' ] = Mock( return_value={ 'image_base64': 'aW1hZ2U=', 'mime_type': 'image/png' } )
            adapter = ProviderAdapter( tools, provider )
            adapter.declarations( [ 'browser_action' ] )
            result = adapter.execute( { 'type': 'tool_use' if provider == 'claude' else 'function_call', 'name': 'browser_action', 'id': 'c', 'call_id': 'c', 'input': { 'action': 'screenshot' }, 'arguments': '{"action":"screenshot"}' } )
            if provider == 'claude':
                self.assertEqual( result[ 0 ][ 'content' ][ 1 ][ 'source' ][ 'data' ], 'aW1hZ2U=' )
            elif provider == 'gemini':
                self.assertEqual( result[ 0 ][ 'result' ][ 1 ][ 'type' ], 'image' )
            elif provider == 'openai':
                self.assertEqual( result[ 0 ][ 'output' ][ 1 ][ 'type' ], 'input_image' )
            else:
                self.assertEqual( result[ 1 ][ 'content' ][ 1 ][ 'type' ], 'input_image' )
            tools.close( )

    def test_preflight_and_redaction( self ) -> None:
        """Purpose: Reject absent credentials before transport and omit raw provider errors."""
        with patch.object( cfg, 'OPENAI_API_KEY', '' ), patch( 'httpx.Client.send' ) as send:
            with self.assertRaises( Error ) as failure:
                HostedTools( ).search_web( 'query', 'model' )
            self.assertEqual( failure.exception.category, 'ValueError' )
            send.assert_not_called( )
        tools = ToolSet( )
        tools.hosted.client = Mock( )
        tools.hosted.client.responses.create.side_effect = RuntimeError( 'secret-key' )
        adapter = ProviderAdapter( tools, 'openai' )
        adapter.declarations( [ 'search_web' ] )
        with self.assertLogs( 'tools', level='ERROR' ) as logs:
            result = adapter.execute( { 'type': 'function_call', 'call_id': 'c', 'name': 'search_web', 'arguments': '{"query":"topic","model":"model"}' } )
        self.assertNotIn( 'secret-key', str( result ) + str( logs.output ) )
        self.assertIn( 'RuntimeError', str( result ) )
        tools.close( )

    def test_sdk_hosted_wire_contracts( self ) -> None:
        """Purpose: Exercise real SDK requests, source preservation, file search, and downloads offline."""
        seen = [ ]
        def respond( request: httpx.Request ) -> httpx.Response:
            """Purpose: Supply offline provider responses for captured SDK HTTP requests."""
            seen.append( request )
            if request.method == 'GET':
                return httpx.Response( 200, content=b'artifact' )
            if request.url.path.endswith( '/search' ):
                return httpx.Response( 200, json={ 'object': 'vector_store.search_results.page', 'data': [ ], 'has_more': False, 'next_page': None, 'search_query': [ 'budget' ] } )
            return httpx.Response( 200, json={ 'id': 'r', 'created_at': 0, 'model': 'model', 'object': 'response', 'status': 'completed', 'output': [ { 'id': 'm', 'type': 'message', 'role': 'assistant', 'status': 'completed', 'content': [ { 'type': 'output_text', 'text': 'answer', 'annotations': [ { 'type': 'url_citation', 'url': 'https://example.com', 'title': 'Source', 'start_index': 0, 'end_index': 6 } ] } ] } ] } )
        with tempfile.TemporaryDirectory( ) as workspace, OpenAI( api_key='fixture', http_client=httpx.Client( transport=httpx.MockTransport( respond ), trust_env=False ) ) as client:
            tools = HostedTools( workspace )
            tools.client = client
            result = tools.search_web( 'topic', 'model', domains=[ 'example.com' ], city='Arlington', country='US' )
            self.assertIn( 'url_citation', str( result ) )
            payload = json.loads( seen[ 0 ].content )
            self.assertEqual( payload[ 'tools' ][ 0 ][ 'filters' ], { 'allowed_domains': [ 'example.com' ] } )
            self.assertFalse( payload[ 'store' ] )
            tools.search_files( 'budget', 'vs-1', max_results=4 )
            self.assertEqual( seen[ 1 ].url.path, '/v1/vector_stores/vs-1/search' )
            self.assertEqual( json.loads( seen[ 1 ].content )[ 'max_num_results' ], 4 )
            tools.interpret( 'Calculate 2+2', 'model' )
            self.assertEqual( json.loads( seen[ 2 ].content )[ 'include' ], [ 'code_interpreter_call.outputs' ] )
            result = tools.download_file( 'cntr-1', 'file-1', 'out/result.txt' )
            self.assertEqual( Path( result[ 'path' ] ).read_bytes( ), b'artifact' )
            self.assertEqual( seen[ 3 ].url.path, '/v1/containers/cntr-1/files/file-1/content' )

    def test_indexing_failure_retains_resource_ids( self ) -> None:
        """Purpose: Retain uploaded resource IDs instead of orphaning them on indexing failure."""
        with tempfile.TemporaryDirectory( ) as workspace:
            Path( workspace, 'data.txt' ).write_text( 'authorized' )
            tools = HostedTools( workspace )
            tools.client = Mock( )
            tools.client.files.create.return_value.id = 'file-kept'
            tools.client.vector_stores.files.create_and_poll.side_effect = RuntimeError( 'failure' )
            result = tools.index_file( 'data.txt', 'vs-kept' )
            self.assertFalse( result[ 'completed' ] )
            self.assertEqual( result[ 'file_id' ], 'file-kept' )
            tools.client.files.delete.assert_not_called( )
            with self.assertRaises( Error ):
                tools.index_file( '../outside.txt', 'vs-kept' )

    def test_images_and_no_overwrite( self ) -> None:
        """Purpose: Decode image bytes and reject replacement or paths outside the workspace."""
        seen = [ ]
        png = base64.b64decode( 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a5xkAAAAASUVORK5CYII=' )
        def respond( request: httpx.Request ) -> httpx.Response:
            """Purpose: Return a PNG fixture through the actual Images SDK."""
            seen.append( json.loads( request.content ) )
            return httpx.Response( 200, json={ 'created': 0, 'data': [ { 'b64_json': base64.b64encode( png ).decode( 'ascii' ) } ] } )
        with tempfile.TemporaryDirectory( ) as workspace, OpenAI( api_key='fixture', http_client=httpx.Client( transport=httpx.MockTransport( respond ), trust_env=False ) ) as client:
            tools = HostedTools( workspace )
            tools.client = client
            result = tools.generate_image( 'A blue square', 'gpt-image-1', 'image.png', background='transparent' )
            self.assertEqual( Path( result[ 'path' ] ).read_bytes( ), png )
            self.assertEqual( seen[ 0 ][ 'output_format' ], 'png' )
            for path in ('image.png', '../outside.png'):
                with self.assertRaises( Error ):
                    tools.generate_image( 'Other', 'gpt-image-1', path )
            self.assertEqual( len( seen ), 1 )

    def test_browser_cleanup_and_validation( self ) -> None:
        """Purpose: Release the runtime after close failures and reject invalid actions before execution."""
        browser = BrowserTools( )
        browser.playwright = Mock( )
        runtime = browser.playwright
        browser.browser = Mock( )
        browser.browser.close.side_effect = RuntimeError( 'close failure' )
        browser.page = Mock( )
        with self.assertRaises( Error ):
            browser.act( 'click', x=True )
        browser.page.mouse.click.assert_not_called( )
        with self.assertRaises( Error ):
            browser.close( )
        runtime.stop.assert_called_once( )
        self.assertIsNone( browser.playwright )
        self.assertIsNone( browser.page )

    def test_complete_openai_workflow( self ) -> None:
        """Purpose: Run a real SDK model/tool/model cycle and verify correlation, history, and cleanup."""
        payloads = [ ]
        def respond( request: httpx.Request ) -> httpx.Response:
            """Purpose: Emit a tool call followed by a final answer using offline HTTP responses."""
            payloads.append( json.loads( request.content ) )
            output = [ { 'type': 'function_call', 'id': 'fc-1', 'call_id': 'call-1', 'name': 'execute_python', 'arguments': '{"code":"print(6)"}', 'status': 'completed' } ] if len( payloads ) == 1 else [ { 'type': 'message', 'id': 'm', 'role': 'assistant', 'status': 'completed', 'content': [ { 'type': 'output_text', 'text': '6', 'annotations': [] } ] } ]
            return httpx.Response( 200, json={ 'id': 'resp-' + str( len( payloads ) ), 'created_at': 0, 'model': 'model', 'object': 'response', 'status': 'completed', 'output': output } )
        workflow = OpenAIWorkflow( )
        client = OpenAI( api_key='fixture', http_client=httpx.Client( transport=httpx.MockTransport( respond ), trust_env=False ) )
        workflow.tools.hosted.client = client
        result = workflow.run( 'Compute six.', 'model', [ 'execute_python' ], max_turns=3 )
        self.assertEqual( result[ 'text' ], '6' )
        self.assertEqual( result[ 'turns' ], 2 )
        self.assertTrue( any( item.get( 'type' ) == 'function_call' for item in payloads[ 1 ][ 'input' ] ) )
        output = next( item for item in payloads[ 1 ][ 'input' ] if item.get( 'type' ) == 'function_call_output' )
        self.assertEqual( output[ 'call_id' ], 'call-1' )
        self.assertEqual( json.loads( output[ 'output' ] )[ 'stdout' ].strip( ), '6' )
        self.assertTrue( client.is_closed( ) )

    def test_bundle_entry_point_and_required_guard( self ) -> None:
        """Purpose: Exercise the standalone import interface and required-workspace guard."""
        sys.path.insert( 0, str( ROOT / 'skills/on-board' ) )
        from scripts.onboard import Error as BundleError, execute_shell
        result = execute_shell( '.', [ sys.executable, '-c', 'print(42)' ] )
        self.assertEqual( result[ 'stdout' ].strip( ), '42' )
        with self.assertRaises( BundleError ):
            execute_shell( '', [ sys.executable ] )

    def test_guards_and_logging_failure( self ) -> None:
        """Purpose: Reject missing and empty required values and preserve logger failure context."""
        from onboard_tools.errors import Logger, throw_if
        for value in ( None, '', ' ', [ ], { }, set( ), ( ) ):
            with self.subTest( value=value ), self.assertRaises( ValueError ):
                throw_if( 'required', value )
        for value in ( 0, False, 'present' ):
            self.assertIsNone( throw_if( 'present', value ) )
        logger = Logger( )
        with patch.object( logger.logger, 'error', side_effect=OSError( 'logging unavailable' ) ), self.assertRaises( Error ) as failure:
            logger.write( Error( ValueError( 'invalid' ) ) )
        self.assertEqual( failure.exception.category, 'OSError' )
        self.assertEqual( failure.exception.cause, 'Logger' )

    def test_browser_navigation_and_startup_cleanup( self ) -> None:
        """Purpose: Exercise navigation, browser reuse, invalid targets, and partial-launch cleanup."""
        runtime = Mock( )
        page = runtime.chromium.launch.return_value.new_page.return_value
        page.url = 'https://example.com/'
        page.title.return_value = 'Example'
        page.viewport_size = { 'width': 1024, 'height': 768 }
        modules = { 'playwright': Mock( ), 'playwright.sync_api': Mock( ) }
        modules[ 'playwright.sync_api' ].sync_playwright.return_value.start.return_value = runtime
        with patch.dict( sys.modules, modules ):
            browser = BrowserTools( )
            self.assertEqual( browser.open( 'https://example.com/' )[ 'title' ], 'Example' )
            browser.open( 'https://example.com/next' )
            runtime.chromium.launch.assert_called_once_with( headless=True )
            for options in ( { 'url': 'file:///tmp/private' }, { 'url': 'https://user:password@example.com' }, { 'url': 'https://example.com', 'headless': 'yes' }, { 'url': 'https://example.com', 'timeout': 0 }, { 'url': 'https://example.com', 'headless': False } ):
                with self.subTest( options=options ), self.assertRaises( Error ):
                    browser.open( **options )
            browser.close( )
            failed = BrowserTools( )
            runtime.chromium.launch.side_effect = RuntimeError( 'launch failed' )
            with self.assertRaises( Error ):
                failed.open( 'https://example.com' )
            self.assertIsNone( failed.playwright )
            runtime.stop.assert_called( )

    def test_browser_actions_and_input_constraints( self ) -> None:
        """Purpose: Exercise every browser action and reject unsupported values before execution."""
        browser = BrowserTools( )
        with self.assertRaises( Error ):
            browser.act( 'screenshot' )
        browser.page = Mock( )
        browser.page.url = 'https://example.com'
        browser.page.screenshot.return_value = b'viewport PNG'
        with patch( 'onboard_tools.browser.time.sleep' ) as wait:
            for action, arguments in ( ('click', { 'x': 1, 'y': 2, 'button': 'right' }), ('double_click', { 'x': 3, 'y': 4 }), ('move', { 'x': 5, 'y': 6 }), ('scroll', { 'scroll_x': -10, 'scroll_y': 30 }), ('type', { 'text': 'Terry' }), ('keypress', { 'keys': [ 'Control', 'A' ] }), ('drag', { 'path': [ [ 1, 2 ], [ 3, 4 ] ] }), ('wait', { 'seconds': 0.5 }), ('screenshot', { }) ):
                result = browser.act( action, **arguments )
                self.assertEqual( result[ 'action' ], action )
            browser.page.mouse.click.assert_called_with( 1, 2, button='right' )
            browser.page.mouse.dblclick.assert_called_with( 3, 4, button='left' )
            browser.page.mouse.wheel.assert_called_with( -10, 30 )
            browser.page.keyboard.type.assert_called_with( 'Terry' )
            browser.page.keyboard.up.assert_any_call( 'Control' )
            browser.page.mouse.up.assert_called_once( )
            wait.assert_called_once_with( 0.5 )
        for action, arguments in ( ('unknown', { }), ('click', { 'button': 'extra' }), ('move', { 'x': -1 }), ('scroll', { 'scroll_y': 1.5 }), ('keypress', { 'keys': [ ' ' ] }), ('drag', { 'path': [ [ 1 ] ] }), ('wait', { 'seconds': float( 'nan' ) }), ('type', { 'text': '' }) ):
            with self.subTest( action=action, arguments=arguments ), self.assertRaises( Error ):
                browser.act( action, **arguments )

    def test_hosted_client_creation_and_store_lifecycle( self ) -> None:
        """Purpose: Lazily create one SDK client and return successful store/index metadata."""
        with tempfile.TemporaryDirectory( ) as workspace, patch.object( cfg, 'OPENAI_API_KEY', 'fixture' ), patch( 'onboard_tools.hosted.OpenAI' ) as factory:
            tools = HostedTools( workspace )
            client = tools.create_client( )
            self.assertIs( tools.create_client( ), client )
            factory.assert_called_once_with( api_key='fixture', timeout=120.0, max_retries=0 )
            client.vector_stores.create.return_value.model_dump.return_value = { 'id': 'vs-1' }
            self.assertEqual( tools.create_store( 'Application documents' ), { 'id': 'vs-1' } )
            client.vector_stores.create.assert_called_once_with( name='Application documents' )
            Path( workspace, 'source.txt' ).write_text( 'authorized document' )
            client.files.create.return_value.id = 'file-1'
            index = client.vector_stores.files.create_and_poll.return_value
            index.status = 'completed'
            index.model_dump.return_value = { 'status': 'completed' }
            result = tools.index_file( 'source.txt', 'vs-1' )
            self.assertTrue( result[ 'completed' ] )
            self.assertEqual( result[ 'index' ][ 'status' ], 'completed' )
            self.assertTrue( tools.upload.closed )
            with self.assertRaises( Error ):
                tools.create_store( '' )

    def test_hosted_constraints_and_artifact_failures( self ) -> None:
        """Purpose: Enforce search limits, preserve location hints, and protect artifact outputs."""
        with tempfile.TemporaryDirectory( ) as workspace:
            tools = HostedTools( workspace )
            tools.client = Mock( )
            tools.client.responses.create.return_value.output_text = 'answer'
            tools.client.responses.create.return_value.model_dump.return_value = { 'output': [ ] }
            tools.search_web( 'query', 'model', city='Arlington' )
            self.assertEqual( tools.tool[ 'user_location' ][ 'city' ], 'Arlington' )
            tools.search_web( 'query', 'model', country='US' )
            self.assertEqual( tools.tool[ 'user_location' ][ 'country' ], 'US' )
            for options in ( { 'domains': 'example.com' }, { 'domains': [ 'https://example.com' ] }, { 'city': 1 }, { 'country': 'usa' }, { 'context_size': 'enormous' } ):
                with self.subTest( options=options ), self.assertRaises( Error ):
                    tools.search_web( 'query', 'model', **options )
            with self.assertRaises( Error ):
                tools.search_files( 'query', 'vs-1', max_results=0 )
            with self.assertRaises( Error ):
                tools.interpret( '', 'model' )
            with self.assertRaises( Error ):
                tools.download_file( 'container', 'file', '../outside.txt' )
            with self.assertRaises( Error ):
                tools.generate_image( 'prompt', 'model', 'file.png', size='invalid' )
            tools.client.images.generate.return_value.data = [ ]
            with self.assertRaises( Error ):
                tools.generate_image( 'prompt', 'model', 'empty.png' )
            self.assertFalse( Path( workspace, 'empty.png' ).exists( ) )

    def test_adapter_registry_and_workflow_failures( self ) -> None:
        """Purpose: Exercise malformed calls, unknown tools, cleanup failures, and bounded model execution."""
        tools = ToolSet( )
        for name, arguments in ( ('missing', { }), ('browser_close', [ ]) ):
            with self.assertRaises( Error ):
                tools.execute( name, arguments )
        adapter = ProviderAdapter( tools, 'openai' )
        for names in ( [ 'missing' ], 'execute_python' ):
            with self.assertRaises( Error ):
                adapter.declarations( names )
        with self.assertRaises( Error ):
            ProviderAdapter( tools, 'unsupported' ).declarations( [ 'execute_python' ] )
        adapter.declarations( [ 'execute_python' ] )
        for call in ( { 'type': 'message' }, { 'type': 'function_call', 'name': 'execute_python', 'call_id': 'c', 'arguments': '[]' }, { 'type': 'function_call', 'name': 'execute_python', 'arguments': '{}' } ):
            with self.assertRaises( Error ):
                adapter.execute( call )
        tools.hosted.client = Mock( )
        with patch.object( tools.browser, 'close', side_effect=RuntimeError( 'close failed' ) ), self.assertRaises( Error ):
            tools.close( )
        self.assertIsNone( tools.hosted.client )
        for max_turns in ( 0, 1 ):
            workflow = OpenAIWorkflow( )
            workflow.tools.hosted.client = Mock( )
            workflow.tools.hosted.client.responses.create.return_value.model_dump.return_value = { 'output': [ { 'type': 'function_call', 'name': 'execute_python', 'call_id': 'c', 'arguments': '{"code":"print(1)"}' } ] }
            if max_turns == 0:
                with self.assertRaises( Error ):
                    workflow.run( 'task', 'model', [ 'execute_python' ], max_turns=0 )
                workflow.tools.close( )
            else:
                result = workflow.run( 'task', 'model', [ 'execute_python' ], max_turns=1 )
                self.assertEqual( result[ 'status' ], 'turn_limit' )
                self.assertIsNone( workflow.tools.hosted.client )

    def test_process_failure_and_platform_timeout_cleanup( self ) -> None:
        """Purpose: Exercise process-start failure and both operating-system timeout cleanup paths."""
        import os
        from onboard_tools import local
        shell = ShellTools( )
        with patch.object( local.subprocess, 'Popen', side_effect=OSError( 'start failed' ) ), self.assertRaises( Error ):
            shell.execute( [ 'missing-executable' ] )
        with self.assertRaises( Error ):
            shell.execute_python( '' )
        for platform in ('nt', 'posix'):
            platform_os = Mock( wraps=os )
            platform_os.name = platform
            platform_os.killpg = Mock( side_effect=ProcessLookupError )
            process = Mock( )
            process.pid = 123
            process.returncode = -9
            process.communicate.side_effect = [ subprocess.TimeoutExpired( 'fixture', 1 ), ('partial', '') ]
            with patch.object( local, 'os', platform_os ), patch.object( local.subprocess, 'CREATE_NEW_PROCESS_GROUP', 512, create=True ), patch.object( local.signal, 'SIGKILL', 9, create=True ), patch.object( local.subprocess, 'Popen', return_value=process ), patch.object( local.subprocess, 'run' ) as taskkill:
                result = shell.execute( [ 'fixture' ], timeout=1 )
            self.assertTrue( result[ 'timed_out' ] )
            process.kill.assert_called_once( )
            if platform == 'nt':
                self.assertEqual( taskkill.call_args.args[ 0 ], [ 'taskkill', '/PID', '123', '/T', '/F' ] )
            else:
                platform_os.killpg.assert_called_once_with( 123, 9 )

    def test_headers_guards_and_documentation( self ) -> None:
        """Purpose: Keep repository headers and full public API documentation aligned with source."""
        import ast
        reference = ( ROOT / 'skills/on-board/references/REFERENCE.md' ).read_text( encoding='utf-8' )
        for path in sorted( ( ROOT / 'skills/on-board/scripts' ).rglob( '*.py' ) ):
            with self.subTest( file=path.name ):
                source = path.read_text( encoding='utf-8' )
                tree = ast.parse( source )
                header = ast.get_docstring( tree )
                for field in ( 'Assembly:                skittles', 'Filename:                ' + path.name, 'Author:                  Terry D. Eppler', 'Created:', 'Last Modified By:', 'Last Modified On:', '<copyright', '<summary>' ):
                    self.assertIn( field, header )
                self.assertTrue( 'Permission is hereby granted' in header or 'THE SOFTWARE IS PROVIDED' in header )
                self.assertIn( path.relative_to( ROOT / 'skills/on-board' ).as_posix( ), reference )
                for node in tree.body:
                    if isinstance( node, ast.ClassDef ):
                        self.assertIn( node.name, reference )
                        methods = [ item for item in node.body if isinstance( item, ast.FunctionDef ) ]
                    elif isinstance( node, ast.FunctionDef ):
                        methods = [ node ]
                    else:
                        continue
                    for method in methods:
                        doc = ast.get_docstring( method )
                        self.assertIn( 'Purpose:', doc )
                        self.assertIn( 'Returns:', doc )
                        self.assertIn( 'def ' + method.name + '(', reference )
                        if method.name == 'throw_if':
                            continue
                        guarded = { item.args[ 1 ].id for item in ast.walk( method ) if isinstance( item, ast.Call ) and isinstance( item.func, ast.Name ) and item.func.id == 'throw_if' and len( item.args ) == 2 and isinstance( item.args[ 1 ], ast.Name ) }
                        for item in ast.walk( method ):
                            if isinstance( item, ast.If ) and isinstance( item.test, ast.UnaryOp ) and isinstance( item.test.op, ast.Not ) and isinstance( item.test.operand, ast.Call ):
                                call = item.test.operand
                                if isinstance( call.func, ast.Name ) and call.func.id == 'isinstance' and len( call.args ) == 2 and isinstance( call.args[ 0 ], ast.Name ) and isinstance( call.args[ 1 ], ast.Name ) and call.args[ 1 ].id == 'str':
                                    self.assertNotIn( call.args[ 0 ].id, guarded )
