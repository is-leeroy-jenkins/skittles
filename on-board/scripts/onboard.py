"""Bundle-directory entry points for On-board tools.

Purpose:
    Provide an offline callable example and expose the uniquely named tool package.

Copyright:
    Copyright © 2026 Terry Eppler. Distributed under the MIT License.
"""
from typing import Any, Dict, List
from .onboard_tools import BrowserTools, Error, HostedTools, OpenAIWorkflow, ProviderAdapter, ShellTools, ToolSet
from .onboard_tools.errors import Logger, throw_if


def execute_shell( workspace: str, command: List[ str ], timeout: int = 30 ) -> Dict[ str, Any ]:
	"""Execute an authorized local command.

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
	"""
	try:
		throw_if( 'workspace', workspace )
		if not isinstance( workspace, str ):
			raise TypeError( 'workspace must be a string.' )
		return ShellTools( workspace ).execute( command, timeout=timeout )
	except Exception as e:
		exception = Error( e )
		exception.module = 'onboard'
		exception.cause = 'execute_shell'
		exception.method = 'execute_shell( workspace: str, command: List[ str ], timeout: int ) -> Dict[ str, Any ]'
		Logger( ).write( exception )
		raise exception from None
