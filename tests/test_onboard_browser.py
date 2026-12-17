"""Optional real-browser lifecycle integration check.

Purpose:
    Exercise Playwright against a temporary local page without external provider access.

Copyright:
    Copyright © 2026 Terry Eppler. Distributed under the MIT License.
"""
import base64
import functools
import os
import sys
import tempfile
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

ROOT = Path( __file__ ).resolve( ).parents[ 1 ]
sys.path.insert( 0, str( ROOT / 'on-board/scripts' ) )
from onboard_tools import BrowserTools


class OnBoardBrowserTests( unittest.TestCase ):
    """Exercise the browser with an installed Chromium executable."""

    @unittest.skipUnless( os.getenv( 'ONBOARD_BROWSER_TESTS' ) == '1', 'Enable ONBOARD_BROWSER_TESTS=1 after installing Playwright Chromium.' )
    def test_local_browser_actions( self ) -> None:
        """Purpose: Navigate, type, click, capture a PNG, and close actual browser resources."""
        from playwright.sync_api import BrowserType
        launch_original = BrowserType.launch
        executable = os.getenv( 'ONBOARD_BROWSER_EXECUTABLE', '' )

        def launch( browser_type: BrowserType, headless: bool ) -> object:
            """Purpose: Select the integration environment's Chromium executable."""
            if executable:
                return launch_original( browser_type, headless=headless, executable_path=executable )
            return launch_original( browser_type, headless=headless )

        with tempfile.TemporaryDirectory( ) as directory:
            Path( directory, 'index.html' ).write_text( '<html><head><title>Onboard test</title></head><body><input style="position:absolute;left:20px;top:20px;width:200px;height:40px"><button style="position:absolute;left:20px;top:100px" onclick="document.title=\'Clicked\'">Press</button></body></html>' )
            server = ThreadingHTTPServer( ( '127.0.0.1', 0 ), functools.partial( SimpleHTTPRequestHandler, directory=directory ) )
            thread = threading.Thread( target=server.serve_forever, daemon=True )
            thread.start( )
            browser = BrowserTools( )
            try:
                with patch.object( BrowserType, 'launch', autospec=True, side_effect=launch ):
                    result = browser.open( f'http://127.0.0.1:{server.server_port}/index.html' )
                self.assertEqual( result[ 'title' ], 'Onboard test' )
                browser.act( 'click', x=40, y=40 )
                browser.act( 'type', text='Terry' )
                self.assertEqual( browser.page.locator( 'input' ).input_value( ), 'Terry' )
                browser.act( 'click', x=40, y=110 )
                self.assertEqual( browser.page.title( ), 'Clicked' )
                screenshot = browser.act( 'screenshot' )
                self.assertTrue( base64.b64decode( screenshot[ 'image_base64' ] ).startswith( b'\x89PNG\r\n\x1a\n' ) )
                self.assertEqual( browser.close( ), { 'closed': True } )
                self.assertIsNone( browser.browser )
                self.assertIsNone( browser.playwright )
            finally:
                browser.close( )
                server.shutdown( )
                server.server_close( )
                thread.join( timeout=5 )
