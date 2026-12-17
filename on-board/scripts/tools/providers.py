"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                adapters.py
      Author:                  Terry D. Eppler
      Created:                 12-16-2026

      Last Modified By:        Terry D. Eppler
      Last Modified On:        12-17-2026
  ******************************************************************************************
  <copyright file='adapters.py' company='Terry D. Eppler'>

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
    adapters.py — On-board provider function-call adapters.

    Purpose:
        Declare selected tools for OpenAI/Grok Responses, Claude Messages, and Gemini
        Interactions; decode complete calls, preserve call IDs, prevent replayed execution,
        and return correlated text, image, and error results in the selected API format.
  </summary>
  ******************************************************************************************

"""
import copy
import json
from typing import Any, Dict, List
from .registry import ToolSet
from .errors import Error, Logger, throw_if


class ProviderAdapter( ):
	"""Wire-format adapter for a caller-owned agent loop.

	Purpose:
	    Expose selected tools, execute complete calls, and preserve provider call IDs.

	Attributes:
	    tools (ToolSet): Application-owned execution context.
	    provider (str): openai, grok, claude, or gemini.
	    names (List[str]): Tools explicitly exposed to this adapter.
	    call (Dict[str, Any]): Most recent complete wire-format call.
	    call_id (str): Provider call correlation identifier.
	    name (str): Requested function name.
	    arguments (Dict[str, Any]): Decoded function arguments.
	    result (Dict[str, Any]): Latest shared-tool result.
	    completed (Dict[str, Any]): Cached results and argument fingerprints by call ID.
	"""
	tools: ToolSet
	provider: str
	names: List[ str ]
	call: Dict[ str, Any ]
	call_id: str
	name: str
	arguments: Dict[ str, Any ]
	result: Dict[ str, Any ]
	completed: Dict[ str, Any ]

	def __init__( self, tools: ToolSet, provider: str ) -> None:
		"""Initialize provider state.

		Purpose:
		    Store the application context without constructing provider clients.

		Args:
		    tools (ToolSet): Existing shared execution context.
		    provider (str): openai, grok, claude, or gemini; selects documented API format.

		Returns:
		    None: Initialize adapter state.
		"""
		self.tools = tools
		self.provider = provider
		self.names = [ ]
		self.call = { }
		self.call_id = ''
		self.name = ''
		self.arguments = { }
		self.result = { }
		self.completed = { }

	def declarations( self, names: List[ str ] ) -> List[ Dict[ str, Any ] ]:
		"""Declare selected tools.

		Purpose:
		    Build the provider wire format and restrict dispatch to the explicitly selected names.

		Args:
		    names (List[str]): Required nonempty list of registered tool names; omit capabilities not authorized for the workflow.

		Returns:
		    List[Dict[str, Any]]: Native function declarations for the selected provider API.

		Raises:
		    Error: If declarations, call structure, correlation IDs, JSON decoding, or result formatting fail.
		"""
		try:
			throw_if( 'names', names )
			if not isinstance( names, list ) or any( not isinstance( name, str ) or name not in self.tools.contracts for name in names ):
				raise ValueError( 'names must contain registered tool names.' )
			if self.provider not in ('openai', 'grok', 'claude', 'gemini'):
				raise ValueError( 'Unsupported provider API.' )
			self.names = names
			declarations = [ ]
			for name in self.names:
				contract = copy.deepcopy( self.tools.contracts[ name ] )
				if self.provider == 'claude':
					declarations.append( { 'name': contract[ 'name' ], 'description': contract[ 'description' ], 'input_schema': contract[ 'parameters' ] } )
				else:
					contract[ 'type' ] = 'function'
					if self.provider in ('openai', 'grok'):
						contract[ 'strict' ] = False
					declarations.append( contract )
			return declarations
		except Exception as e:
			exception = Error( e )
			exception.module = 'onboard_tools.adapters'
			exception.cause = 'ProviderAdapter'
			exception.method = 'declarations( self, names: List[ str ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception from None

	def execute( self, call: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]:
		"""Execute one complete provider call.

		Purpose:
		    Decode arguments, enforce exposed tools, execute once per call ID, and format the result.

		Args:
		    call (Dict[str, Any]): Complete JSON-compatible function_call item, Claude tool_use block, or Gemini function_call step; convert typed SDK items with model_dump(mode="json").

		Returns:
		    List[Dict[str, Any]]: Provider result items; append all items to the appropriate follow-up input.

		Raises:
		    Error: If declarations, call structure, correlation IDs, JSON decoding, or result formatting fail.
		"""
		try:
			throw_if( 'call', call )
			self.call = call
			expected = 'tool_use' if self.provider == 'claude' else 'function_call'
			if self.call.get( 'type' ) != expected:
				raise ValueError( 'Expected a complete provider function call.' )
			self.name = self.call.get( 'name' )
			self.call_id = self.call.get( 'call_id' ) if self.provider in ('openai', 'grok') else self.call.get( 'id' )
			throw_if( 'name', self.name )
			throw_if( 'call_id', self.call_id )
			if self.name not in self.names:
				raise ValueError( 'Call must identify an explicitly exposed tool.' )
			raw = self.call.get( 'input' ) if self.provider == 'claude' else self.call.get( 'arguments' )
			self.arguments = json.loads( raw ) if isinstance( raw, str ) else raw
			if not isinstance( self.arguments, dict ):
				raise ValueError( 'Function arguments must decode to an object.' )
			fingerprint = json.dumps( [ self.name, self.arguments ], sort_keys=True, allow_nan=False )
			if self.call_id in self.completed:
				if self.completed[ self.call_id ][ 'fingerprint' ] != fingerprint:
					raise ValueError( 'A completed call ID cannot be reused for different arguments.' )
				return copy.deepcopy( self.completed[ self.call_id ][ 'items' ] )
			try:
				self.result = self.tools.execute( self.name, self.arguments )
			except Error as failure:
				self.result = { 'error': { 'category': failure.category, 'method': failure.method, 'message': 'Operation failed. Check the documented arguments, configured credentials, permissions, and backend availability before retrying.' } }
			metadata = { key: value for key, value in self.result.items( ) if key != 'image_base64' }
			text = json.dumps( metadata, ensure_ascii=False, allow_nan=False )
			image = self.result.get( 'image_base64', '' )
			items = [ ]
			if self.provider == 'claude':
				content = [ { 'type': 'text', 'text': text } ]
				if image:
					content.append( { 'type': 'image', 'source': { 'type': 'base64', 'media_type': 'image/png', 'data': image } } )
				items = [ { 'type': 'tool_result', 'tool_use_id': self.call_id, 'content': content, 'is_error': 'error' in self.result } ]
			elif self.provider == 'gemini':
				content = [ { 'type': 'text', 'text': text } ]
				if image:
					content.append( { 'type': 'image', 'mime_type': 'image/png', 'data': image } )
				items = [ { 'type': 'function_result', 'name': self.name, 'call_id': self.call_id, 'result': content } ]
			elif self.provider == 'openai':
				output = text
				if image:
					output = [ { 'type': 'input_text', 'text': text }, { 'type': 'input_image', 'image_url': 'data:image/png;base64,' + image } ]
				items = [ { 'type': 'function_call_output', 'call_id': self.call_id, 'output': output } ]
			else:
				items = [ { 'type': 'function_call_output', 'call_id': self.call_id, 'output': text } ]
				if image:
					items.append( { 'role': 'user', 'content': [ { 'type': 'input_text', 'text': 'Screenshot returned by tool call ' + self.call_id }, { 'type': 'input_image', 'image_url': 'data:image/png;base64,' + image } ] } )
			self.completed[ self.call_id ] = { 'fingerprint': fingerprint, 'items': copy.deepcopy( items ) }
			return items
		except Exception as e:
			exception = Error( e )
			exception.module = 'onboard_tools.adapters'
			exception.cause = 'ProviderAdapter'
			exception.method = 'execute( self, call: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception from None
