"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                test_onboard_browser.py
      Author:                  Terry D. Eppler
      Created:                 12-16-2026

      Last Modified By:        Terry D. Eppler
      Last Modified On:        12-17-2026
  ******************************************************************************************
  <copyright file='test_onboard_browser.py' company='Terry D. Eppler'>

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
    test_onboard_browser.py — On-board browser integration tests.

    Purpose:
        Exercise browser navigation, input, pointer actions, screenshots, and resource cleanup
        against a temporary local page when the integration browser is installed.
  </summary>
  ******************************************************************************************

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
sys.path.insert( 0, str( ROOT / 'skills/on-board/scripts' ) )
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
