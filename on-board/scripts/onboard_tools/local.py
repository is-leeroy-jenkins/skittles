"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                local.py
      Author:                  Terry D. Eppler
      Created:                 12-16-2026

      Last Modified By:        Terry D. Eppler
      Last Modified On:        12-17-2026
  ******************************************************************************************
  <copyright file='local.py' company='Terry D. Eppler'>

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
    local.py — On-board local command and Python tools.

    Purpose:
        Execute literal command argument lists and isolated Python processes; select workspace
        working directories, capture stdout/stderr and exit codes, and terminate timed-out
        process groups using the supported operating-system execution path.
  </summary>
  ******************************************************************************************

"""
import os
import signal
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List
from .errors import Error, Logger, throw_if


class ShellTools( ):
	"""Local command execution.

	Purpose:
	    Run authorized commands with bounded duration and an explicit working directory.

	Attributes:
	    workspace (Path): Root for selecting working directories.
	    command (List[str]): Program and literal arguments; shell expansion is disabled.
	    directory (Path): Resolved working directory.
	    timeout (int): Maximum execution duration in seconds.
	    code (str): Python source for the local Python interpreter.
	    process (Any): Most recent subprocess handle.
	    stdout (str): Captured standard output.
	    stderr (str): Captured standard error.
	"""
	workspace: Path
	command: List[ str ]
	directory: Path
	timeout: int
	code: str
	process: Any
	stdout: str
	stderr: str

	def __init__( self, workspace: str = '.' ) -> None:
		"""Initialize local execution state.

		Purpose:
		    Store the workspace without executing commands.

		Args:
		    workspace (str): Root for working directories; defaults to the current directory.

		Returns:
		    None: Initialize instance state.
		"""
		self.workspace = Path( workspace ).resolve( )
		self.command = [ ]
		self.directory = self.workspace
		self.timeout = 30
		self.code = ''
		self.process = None
		self.stdout = ''
		self.stderr = ''

	def execute( self, command: List[ str ], directory: str = '.', timeout: int = 30 ) -> Dict[ str, Any ]:
		"""Execute a local command.

		Purpose:
		    Capture stdout and stderr, preserve nonzero exit codes, and terminate the process tree after a timeout.

		Args:
		    command (List[str]): Required executable and arguments; no implicit shell.
		    directory (str): Working directory inside the workspace; defaults to its root.
		    timeout (int): Integer duration from 1 through 300 seconds; defaults to 30.

		Returns:
		    Dict[str, Any]: exit_code, stdout, stderr, timed_out, and working_directory.

		Raises:
		    Error: If argument constraints, process startup, execution, or timeout cleanup fail.
		"""
		try:
			throw_if( 'command', command )
			throw_if( 'directory', directory )
			if not isinstance( command, list ) or any( not isinstance( item, str ) for item in command ) or not command[ 0 ].strip( ):
				raise TypeError( 'command must contain an executable and string arguments.' )
			if type( timeout ) is not int or not 1 <= timeout <= 300:
				raise ValueError( 'timeout must be an integer from 1 through 300.' )
			self.command = command
			self.directory = (self.workspace / directory).resolve( )
			self.timeout = timeout
			if not self.directory.is_relative_to( self.workspace ) or not self.directory.is_dir( ):
				raise ValueError( 'directory must exist inside the workspace.' )
			self.process = subprocess.Popen( self.command, cwd=self.directory, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='replace', shell=False, start_new_session=os.name != 'nt', creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == 'nt' else 0 )
			try:
				self.stdout, self.stderr = self.process.communicate( timeout=self.timeout )
				return { 'exit_code': self.process.returncode, 'stdout': self.stdout, 'stderr': self.stderr, 'timed_out': False, 'working_directory': str( self.directory ) }
			except subprocess.TimeoutExpired:
				if os.name == 'nt':
					subprocess.run( [ 'taskkill', '/PID', str( self.process.pid ), '/T', '/F' ], capture_output=True, timeout=10, check=False )
				else:
					try:
						os.killpg( self.process.pid, signal.SIGKILL )
					except ProcessLookupError:
						pass
				self.process.kill( )
				self.stdout, self.stderr = self.process.communicate( timeout=10 )
				return { 'exit_code': self.process.returncode, 'stdout': self.stdout, 'stderr': self.stderr, 'timed_out': True, 'working_directory': str( self.directory ) }
		except Exception as e:
			exception = Error( e )
			exception.module = 'onboard_tools.local'
			exception.cause = 'ShellTools'
			exception.method = "execute( self, command: List[ str ], directory: str = '.', timeout: int = 30 ) -> Dict[ str, Any ]"
			Logger( ).write( exception )
			raise exception from None

	def execute_python( self, code: str, directory: str = '.', timeout: int = 30 ) -> Dict[ str, Any ]:
		"""Execute Python locally.

		Purpose:
		    Use this application interpreter in a fresh isolated process, without invoking a hosted model.

		Args:
		    code (str): Required nonblank Python source.
		    directory (str): Workspace-relative working directory.
		    timeout (int): Integer duration from 1 through 300 seconds; defaults to 30.

		Returns:
		    Dict[str, Any]: The command execution result.

		Raises:
		    Error: If argument constraints, process startup, execution, or timeout cleanup fail.
		"""
		try:
			throw_if( 'code', code )
			self.code = code
			self.command = [ sys.executable, '-I', '-c', self.code ]
			return self.execute( self.command, directory=directory, timeout=timeout )
		except Exception as e:
			exception = Error( e )
			exception.module = 'onboard_tools.local'
			exception.cause = 'ShellTools'
			exception.method = "execute_python( self, code: str, directory: str = '.', timeout: int = 30 ) -> Dict[ str, Any ]"
			Logger( ).write( exception )
			raise exception from None
