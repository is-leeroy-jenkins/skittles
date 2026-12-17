"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                browser.py
      Author:                  Terry D. Eppler
      Created:                 12-16-2026

      Last Modified By:        Terry D. Eppler
      Last Modified On:        12-17-2026
  ******************************************************************************************
  <copyright file='browser.py' company='Terry D. Eppler'>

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
    browser.py — On-board persistent browser tools.

    Purpose:
        Open and navigate a local Chromium page; click, double-click, move, scroll, type, press
        keyboard chords, drag, wait, capture viewport PNG screenshots, and release resources
        during normal cleanup or partial startup failure.
  </summary>
  ******************************************************************************************

"""
import base64
import math
import time
from typing import Any, Dict, List, Optional
from urllib.parse import urlsplit
from .errors import Error, Logger, throw_if


class BrowserTools( ):
	"""Persistent browser control.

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
	"""
	playwright: Any
	browser: Any
	page: Any
	url: str
	headless: bool
	timeout: int
	action: str
	x: int
	y: int
	scroll_x: int
	scroll_y: int
	text: str
	button: str
	keys: List[ str ]
	path: List[ List[ int ] ]
	seconds: float

	def __init__( self ) -> None:
		"""Initialize browser state.

		Purpose:
		    Defer starting Playwright and Chromium until open is called.

		Returns:
		    None: Initialize instance members.
		"""
		self.playwright = None
		self.browser = None
		self.page = None
		self.url = ''
		self.headless = True
		self.timeout = 30
		self.action = ''
		self.x = 0
		self.y = 0
		self.scroll_x = 0
		self.scroll_y = 0
		self.text = ''
		self.button = 'left'
		self.keys = [ ]
		self.path = [ ]
		self.seconds = 1.0

	def open( self, url: str, headless: bool = True, timeout: int = 30 ) -> Dict[ str, Any ]:
		"""Open or navigate the browser.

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
		"""
		try:
			throw_if( 'url', url )
			parsed = urlsplit( url )
			if parsed.scheme not in ('http', 'https') or not parsed.hostname or parsed.username or parsed.password:
				raise ValueError( 'url must be an absolute HTTP(S) URL without credentials.' )
			if type( headless ) is not bool or type( timeout ) is not int or not 1 <= timeout <= 120:
				raise ValueError( 'headless must be boolean and timeout must be 1 through 120.' )
			if self.browser is not None and headless != self.headless:
				raise ValueError( 'Close the existing browser before changing headless mode.' )
			self.url = url
			self.headless = headless
			self.timeout = timeout
			if self.playwright is None:
				from playwright.sync_api import sync_playwright
				self.playwright = sync_playwright( ).start( )
				try:
					self.browser = self.playwright.chromium.launch( headless=self.headless )
					self.page = self.browser.new_page( viewport={ 'width': 1024, 'height': 768 } )
				except Exception:
					self.close( )
					raise
			self.page.goto( self.url, wait_until='domcontentloaded', timeout=self.timeout * 1000 )
			return { 'url': self.page.url, 'title': self.page.title( ), 'viewport': self.page.viewport_size }
		except Exception as e:
			exception = Error( e )
			exception.module = 'onboard_tools.browser'
			exception.cause = 'BrowserTools'
			exception.method = 'open( self, url: str, headless: bool = True, timeout: int = 30 ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception from None

	def act( self, action: str, x: int = 0, y: int = 0, text: str = '', button: str = 'left', scroll_x: int = 0, scroll_y: int = 0, keys: Optional[ List[ str ] ] = None, path: Optional[ List[ List[ int ] ] ] = None, seconds: float = 1.0 ) -> Dict[ str, Any ]:
		"""Perform a browser action.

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
		"""
		try:
			throw_if( 'action', action )
			if action not in ('click', 'double_click', 'move', 'scroll', 'type', 'keypress', 'drag', 'wait', 'screenshot'):
				raise ValueError( 'Unsupported browser action.' )
			if self.page is None:
				raise ValueError( 'Open the browser before performing an action.' )
			self.action = action
			self.x = x
			self.y = y
			self.text = text
			self.button = button
			self.scroll_x = scroll_x
			self.scroll_y = scroll_y
			self.keys = keys if keys is not None else [ ]
			self.path = path if path is not None else [ ]
			self.seconds = seconds
			if self.action in ('click', 'double_click', 'move', 'scroll'):
				if type( self.x ) is not int or type( self.y ) is not int or not 0 <= self.x < 1024 or not 0 <= self.y < 768:
					raise ValueError( 'Pointer coordinates must be integers inside the 1024 by 768 viewport.' )
			if self.action in ('click', 'double_click') and self.button not in ('left', 'middle', 'right'):
				raise ValueError( 'Unsupported mouse button.' )
			if self.action == 'click':
				self.page.mouse.click( self.x, self.y, button=self.button )
			elif self.action == 'double_click':
				self.page.mouse.dblclick( self.x, self.y, button=self.button )
			elif self.action == 'move':
				self.page.mouse.move( self.x, self.y )
			elif self.action == 'scroll':
				if type( self.scroll_x ) is not int or type( self.scroll_y ) is not int:
					raise ValueError( 'Scroll distances must be integers.' )
				self.page.mouse.move( self.x, self.y )
				self.page.mouse.wheel( self.scroll_x, self.scroll_y )
			elif self.action == 'type':
				throw_if( 'text', self.text )
				self.page.keyboard.type( self.text )
			elif self.action == 'keypress':
				throw_if( 'keys', self.keys )
				if not isinstance( self.keys, list ) or any( not isinstance( key, str ) or not key.strip( ) for key in self.keys ):
					raise ValueError( 'keys must contain nonblank Playwright key names.' )
				pressed = [ ]
				try:
					for key in self.keys:
						self.page.keyboard.down( key )
						pressed.append( key )
				finally:
					for key in reversed( pressed ):
						self.page.keyboard.up( key )
			elif self.action == 'drag':
				throw_if( 'path', self.path )
				if not isinstance( self.path, list ) or len( self.path ) < 2 or any( not isinstance( point, list ) or len( point ) != 2 or type( point[ 0 ] ) is not int or type( point[ 1 ] ) is not int or not 0 <= point[ 0 ] < 1024 or not 0 <= point[ 1 ] < 768 for point in self.path ):
					raise ValueError( 'path must contain at least two viewport [x,y] integer points.' )
				self.page.mouse.move( self.path[ 0 ][ 0 ], self.path[ 0 ][ 1 ] )
				self.page.mouse.down( )
				try:
					for point in self.path[ 1: ]:
						self.page.mouse.move( point[ 0 ], point[ 1 ] )
				finally:
					self.page.mouse.up( )
			elif self.action == 'wait':
				if type( self.seconds ) not in (int, float) or not math.isfinite( self.seconds ) or not 0 <= self.seconds <= 10:
					raise ValueError( 'seconds must be finite and between 0 and 10.' )
				time.sleep( self.seconds )
			elif self.action == 'screenshot':
				return { 'action': self.action, 'url': self.page.url, 'mime_type': 'image/png', 'image_base64': base64.b64encode( self.page.screenshot( full_page=False ) ).decode( 'ascii' ) }
			return { 'action': self.action, 'url': self.page.url }
		except Exception as e:
			exception = Error( e )
			exception.module = 'onboard_tools.browser'
			exception.cause = 'BrowserTools'
			exception.method = "act( self, action: str, x: int = 0, y: int = 0, text: str = '', button: str = 'left', scroll_x: int = 0, scroll_y: int = 0, keys: Optional[ List[ str ] ] = None, path: Optional[ List[ List[ int ] ] ] = None, seconds: float = 1.0 ) -> Dict[ str, Any ]"
			Logger( ).write( exception )
			raise exception from None

	def close( self ) -> Dict[ str, Any ]:
		"""Close the browser.

		Purpose:
		    Release Chromium and Playwright even if closing the browser fails.

		Returns:
		    Dict[str, Any]: Confirmation that browser resources were released.

		Raises:
		    Error: If navigation, action constraints, browser startup, or resource cleanup fail.
		"""
		try:
			try:
				if self.browser is not None:
					self.browser.close( )
			finally:
				self.page = None
				self.browser = None
				if self.playwright is not None:
					try:
						self.playwright.stop( )
					finally:
						self.playwright = None
			return { 'closed': True }
		except Exception as e:
			exception = Error( e )
			exception.module = 'onboard_tools.browser'
			exception.cause = 'BrowserTools'
			exception.method = 'close( self ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception from None
