"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                errors.py
      Author:                  Terry D. Eppler
      Created:                 12-16-2026

      Last Modified By:        Terry D. Eppler
      Last Modified On:        12-17-2026
  ******************************************************************************************
  <copyright file='errors.py' company='Terry D. Eppler'>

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
    errors.py — On-board input guards, errors, and logging.

    Purpose:
        Guard required arguments with throw_if, preserve originating exception categories,
        attach module/class/method context, and log failures without raw provider messages.
  </summary>
  ******************************************************************************************

"""
import logging


def throw_if( name: str, value: object ) -> None:
	"""Validate that a required argument has a usable value.

	Purpose:
	    Reject missing values before execution.

	Args:
	    name (str): Argument name.
	    value (object): Candidate argument.

	Returns:
	    None: Complete validation without changing the value.

	Raises:
	    ValueError: If the value is missing, blank, or an empty collection.
	"""
	if value is None:
		raise ValueError( f'Argument "{name}" cannot be empty!' )
	if isinstance( value, str ) and not value.strip( ):
		raise ValueError( f'Argument "{name}" cannot be empty!' )
	if isinstance( value, (list, tuple, dict, set) ) and len( value ) == 0:
		raise ValueError( f'Argument "{name}" cannot be empty!' )


class Error( Exception ):
	"""Contextual operation failure.

	Purpose:
	    Retain the error category without exposing provider messages or credentials.

	Attributes:
	    module (str): Originating module.
	    cause (str): Originating class.
	    method (str): Originating method signature.
	    category (str): Original exception class name.
	"""
	module: str
	cause: str
	method: str
	category: str

	def __init__( self, error: Exception ) -> None:
		"""Initialize an error.

		Purpose:
		    Store exception classification without copying raw request details.

		Args:
		    error (Exception): Original failure.

		Returns:
		    None: Initialize exception state.
		"""
		self.module = 'onboard_tools'
		self.cause = ''
		self.method = ''
		self.category = error.category if isinstance( error, Error ) else type( error ).__name__
		super( ).__init__( f'On-board operation failed ({self.category}).' )


class Logger( ):
	"""Application-controlled error logger.

	Purpose:
	    Emit operation context without installing handlers or logging input data.

	Attributes:
	    logger (logging.Logger): Named application logger.
	"""
	logger: logging.Logger

	def __init__( self ) -> None:
		"""Initialize logging.

		Purpose:
		    Reuse the application's logging configuration.

		Returns:
		    None: Initialize the logger reference.
		"""
		self.logger = logging.getLogger( 'onboard_tools' )

	def write( self, exception: Error ) -> None:
		"""Log an operation failure.

		Purpose:
		    Record only nonsecret exception context.

		Args:
		    exception (Error): Contextual failure.

		Returns:
		    None: Emit a log record.

		Raises:
		    Error: If the logger cannot record the operation context.
		"""
		try:
			throw_if( 'exception', exception )
			self.logger.error( '%s.%s %s: %s', exception.module, exception.cause, exception.method, exception.category )
		except Exception as e:
			failure = Error( e )
			failure.module = 'onboard_tools.errors'
			failure.cause = 'Logger'
			failure.method = 'write( self, exception: Error ) -> None'
			raise failure from None
