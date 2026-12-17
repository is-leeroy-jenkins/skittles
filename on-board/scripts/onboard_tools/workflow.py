"""Bounded OpenAI workflow using the shared On-board tool implementations.

Purpose:
    Provide a complete callable integration while preserving application control of tools.

Copyright:
    Copyright © 2026 Terry Eppler. Distributed under the MIT License.
"""
from typing import Any, Dict, List
from .adapters import ProviderAdapter
from .registry import ToolSet
from .errors import Error, Logger, throw_if


class OpenAIWorkflow( ):
	"""Bounded OpenAI Responses tool loop.

	Purpose:
	    Run explicitly selected tools and retain full model output between turns.

	Attributes:
	    tools (ToolSet): Owned tool execution context.
	    adapter (ProviderAdapter): OpenAI declaration and result adapter.
	    task (str): User task.
	    model (str): Caller-selected OpenAI model.
	    names (List[str]): Explicit tool exposure list.
	    max_turns (int): Maximum model requests.
	    history (List[Dict[str, Any]]): Full response output and correlated tool results.
	    request (Dict[str, Any]): Current Responses API request.
	    response (Any): Latest typed SDK response.
	"""
	tools: ToolSet
	adapter: ProviderAdapter
	task: str
	model: str
	names: List[ str ]
	max_turns: int
	history: List[ Dict[ str, Any ] ]
	request: Dict[ str, Any ]
	response: Any

	def __init__( self, workspace: str = '.' ) -> None:
		"""Initialize a workflow.

		Purpose:
		    Create local state without executing a model request or tool.

		Args:
		    workspace (str): Local workspace; defaults to current directory.

		Returns:
		    None: Initialize workflow members.
		"""
		self.tools = ToolSet( workspace )
		self.adapter = ProviderAdapter( self.tools, 'openai' )
		self.task = ''
		self.model = ''
		self.names = [ ]
		self.max_turns = 8
		self.history = [ ]
		self.request = { }
		self.response = None

	def run( self, task: str, model: str, names: List[ str ], max_turns: int = 8 ) -> Dict[ str, Any ]:
		"""Run the tool workflow.

		Purpose:
		    Preserve complete response items, process every function call, and close owned resources.

		Args:
		    task (str): Required nonblank task.
		    model (str): Required Responses model supporting function calling.
		    names (List[str]): Required explicit list of tools available to this task.
		    max_turns (int): Maximum model requests from 1 through 32; defaults to 8.

		Returns:
		    Dict[str, Any]: text, status, response, and model request count.

		Raises:
		    Error: If validation, provider execution, or local file handling fails.
		"""
		try:
			throw_if( 'task', task )
			throw_if( 'model', model )
			throw_if( 'names', names )
			if not isinstance( task, str ) or not isinstance( model, str ):
				raise TypeError( 'task and model must be strings.' )
			if type( max_turns ) is not int or not 1 <= max_turns <= 32:
				raise ValueError( 'max_turns must be an integer from 1 through 32.' )
			self.task = task
			self.model = model
			self.names = names
			self.max_turns = max_turns
			self.history = [ { 'role': 'user', 'content': self.task } ]
			self.adapter.completed.clear( )
			declarations = self.adapter.declarations( self.names )
			try:
				for turn in range( self.max_turns ):
					self.request = { 'model': self.model, 'input': self.history, 'tools': declarations, 'store': False, 'include': [ 'reasoning.encrypted_content' ], 'parallel_tool_calls': False }
					self.response = self.tools.hosted.create_client( ).responses.create( **self.request )
					payload = self.response.model_dump( mode='json' )
					self.history.extend( payload[ 'output' ] )
					calls = [ item for item in payload[ 'output' ] if item[ 'type' ] == 'function_call' ]
					if not calls:
						return { 'text': self.response.output_text, 'status': self.response.status, 'response': payload, 'turns': turn + 1 }
					for call in calls:
						self.history.extend( self.adapter.execute( call ) )
				return { 'text': '', 'status': 'turn_limit', 'response': self.response.model_dump( mode='json' ), 'turns': self.max_turns }
			finally:
				self.tools.close( )
		except Exception as e:
			exception = Error( e )
			exception.module = 'onboard_tools.workflow'
			exception.cause = 'OpenAIWorkflow'
			exception.method = 'run( self, task: str, model: str, names: List[ str ], max_turns: int = 8 ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception from None
