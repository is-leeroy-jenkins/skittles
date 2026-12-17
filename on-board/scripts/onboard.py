"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                onboard.py
      Author:                  Terry D. Eppler
      Created:                 12-16-2026

      Last Modified By:        Terry D. Eppler
      Last Modified On:        12-17-2026
  ******************************************************************************************
  <copyright file='onboard.py' company='Terry D. Eppler'>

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
    onboard.py — On-board application entry points.

    Purpose:
        Expose BrowserTools, HostedTools, ShellTools, ToolSet, ProviderAdapter, OpenAIWorkflow,
        and Error; execute authorized local commands through the bundle-directory interface.
  </summary>
  ******************************************************************************************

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
		return ShellTools( workspace ).execute( command, timeout=timeout )
	except Exception as e:
		exception = Error( e )
		exception.module = 'onboard'
		exception.cause = 'execute_shell'
		exception.method = 'execute_shell( workspace: str, command: List[ str ], timeout: int ) -> Dict[ str, Any ]'
		Logger( ).write( exception )
		raise exception from None
