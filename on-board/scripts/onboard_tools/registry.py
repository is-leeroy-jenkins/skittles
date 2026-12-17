"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                registry.py
      Author:                  Terry D. Eppler
      Created:                 12-16-2026

      Last Modified By:        Terry D. Eppler
      Last Modified On:        12-17-2026
  ******************************************************************************************
  <copyright file='registry.py' company='Terry D. Eppler'>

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
    registry.py — On-board callable tool registry.

    Purpose:
        Load the twelve tool contracts, bind explicitly named operations to their shared
        implementations, dispatch argument dictionaries, and close browser and SDK resources.
  </summary>
  ******************************************************************************************

"""
import json
from pathlib import Path
from typing import Any, Callable, Dict
from .browser import BrowserTools
from .hosted import HostedTools
from .local import ShellTools
from .errors import Error, Logger, throw_if


class ToolSet( ):
	"""Application-owned tool execution context.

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
	"""
	hosted: HostedTools
	shell: ShellTools
	browser: BrowserTools
	contracts: Dict[ str, Any ]
	operations: Dict[ str, Callable ]
	name: str
	arguments: Dict[ str, Any ]

	def __init__( self, workspace: str = '.' ) -> None:
		"""Initialize a tool context.

		Purpose:
		    Load contracts and instantiate backends without executing tools or requests.

		Args:
		    workspace (str): Local file and working-directory root; defaults to current directory.

		Returns:
		    None: Initialize tool state.
		"""
		self.hosted = HostedTools( workspace )
		self.shell = ShellTools( workspace )
		self.browser = BrowserTools( )
		self.contracts = json.loads( Path( __file__ ).with_name( 'contracts.json' ).read_text( encoding='utf-8' ) )
		self.operations = { 'search_web': self.hosted.search_web, 'create_store': self.hosted.create_store,
			'index_file': self.hosted.index_file, 'search_files': self.hosted.search_files,
			'interpret': self.hosted.interpret, 'download_file': self.hosted.download_file,
			'generate_image': self.hosted.generate_image, 'execute_shell': self.shell.execute,
			'execute_python': self.shell.execute_python, 'browser_open': self.browser.open,
			'browser_action': self.browser.act, 'browser_close': self.browser.close }
		self.name = ''
		self.arguments = { }

	def execute( self, name: str, arguments: Dict[ str, Any ] ) -> Dict[ str, Any ]:
		"""Execute a named tool.

		Purpose:
		    Dispatch only registered operations; each operation validates its public arguments.

		Args:
		    name (str): Required registered tool name.
		    arguments (Dict[str, Any]): Required keyword mapping; an empty mapping is valid for browser_close.

		Returns:
		    Dict[str, Any]: Operation result.

		Raises:
		    Error: If operation lookup, dispatch arguments, tool execution, or resource cleanup fail.
		"""
		try:
			throw_if( 'name', name )
			if name not in self.operations:
				raise ValueError( 'Unknown tool name.' )
			if not isinstance( arguments, dict ):
				raise TypeError( 'arguments must be a dictionary.' )
			self.name = name
			self.arguments = arguments
			return self.operations[ self.name ]( **self.arguments )
		except Exception as e:
			exception = Error( e )
			exception.module = 'onboard_tools.registry'
			exception.cause = 'ToolSet'
			exception.method = 'execute( self, name: str, arguments: Dict[ str, Any ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception from None

	def close( self ) -> Dict[ str, Any ]:
		"""Close tool resources.

		Purpose:
		    Release browser and SDK resources when the owning workflow ends.

		Returns:
		    Dict[str, Any]: Confirmation of cleanup.

		Raises:
		    Error: If operation lookup, dispatch arguments, tool execution, or resource cleanup fail.
		"""
		try:
			try:
				return self.browser.close( )
			finally:
				if self.hosted.client is not None:
					self.hosted.client.close( )
					self.hosted.client = None
		except Exception as e:
			exception = Error( e )
			exception.module = 'onboard_tools.registry'
			exception.cause = 'ToolSet'
			exception.method = 'close( self ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception from None
