"""Explicit dispatch for On-board callable tools.

Purpose:
    Share one tool implementation across application imports and provider adapters.

Copyright:
    Copyright © 2026 Terry Eppler. Distributed under the MIT License.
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
		    Error: If validation, provider execution, or local file handling fails.
		"""
		try:
			throw_if( 'name', name )
			if not isinstance( name, str ) or name not in self.operations:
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
		    Error: If validation, provider execution, or local file handling fails.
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
