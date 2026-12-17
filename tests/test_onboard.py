"""On-board regression tests.

Purpose:
    Verify provider wire formats with the real SDK and exercise local execution.

Copyright:
    Copyright © 2026 Terry Eppler. Distributed under the MIT License.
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
PACKAGE = ROOT / 'on-board/scripts'
sys.path.insert( 0, str( PACKAGE ) )
from onboard_tools import BrowserTools, Error, HostedTools, OpenAIWorkflow, ProviderAdapter, ShellTools, ToolSet
from onboard_tools import config as cfg


class OnBoardTests( unittest.TestCase ):
    """Exercise callable tools and complete provider call/result cycles."""

    def test_import_without_execution( self ) -> None:
        """Purpose: Import and construct tools without network requests or subprocesses."""
        script = "from unittest.mock import patch; import sys; sys.path.insert(0, sys.argv[1]);\nwith patch('subprocess.Popen', side_effect=AssertionError('process')), patch('httpx.Client.send', side_effect=AssertionError('network')):\n import onboard_tools\n onboard_tools.ToolSet()\n"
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
        with self.assertLogs( 'onboard_tools', level='ERROR' ) as logs:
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
