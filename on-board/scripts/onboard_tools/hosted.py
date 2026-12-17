"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                hosted.py
      Author:                  Terry D. Eppler
      Created:                 12-16-2026

      Last Modified By:        Terry D. Eppler
      Last Modified On:        12-17-2026
  ******************************************************************************************
  <copyright file='hosted.py' company='Terry D. Eppler'>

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
    hosted.py — On-board OpenAI hosted tools.

    Purpose:
        Create a reusable OpenAI client; perform web search with domain and location options;
        create vector stores, upload and index files, retrieve matching chunks, interpret code,
        download container artifacts, and generate PNG files within the workspace boundary.
  </summary>
  ******************************************************************************************

"""
from __future__ import annotations
import base64
import re
from pathlib import Path
from typing import Any, BinaryIO, Dict, List, Optional
from openai import OpenAI
from . import config as cfg
from .errors import Error, Logger, throw_if


class HostedTools( ):
	"""OpenAI-hosted tool backends.

	Purpose:
	    Execute hosted operations independently of the calling agent provider.

	Attributes:
	    workspace (Path): Local file boundary for uploads and generated artifacts.
	    api_key (str): OpenAI credential obtained through config.py.
	    client (Optional[OpenAI]): Lazily constructed SDK client.
	    request (Dict[str, Any]): Latest provider request.
	    response (Any): Latest typed SDK response.
	    query (str): Search question or interpreter task.
	    model (str): Explicitly selected model identifier.
	    domains (List[str]): Web-search domain restrictions.
	    city (str): Optional approximate search location.
	    country (str): Optional two-letter search country.
	    context_size (str): Web-search context size.
	    store_name (str): Vector-store display name.
	    vector_store_id (str): Existing vector store to query or index.
	    file_path (Path): Local upload or output path.
	    file_id (str): Uploaded or container file identifier.
	    container_id (str): Code-interpreter container identifier.
	    max_results (int): File-search result limit.
	    prompt (str): Image-generation instruction.
	    size (str): Image dimensions.
	    background (str): Image background choice.
	    tool (Dict[str, Any]): Hosted tool configuration.
	    upload (Optional[BinaryIO]): Open upload stream during indexing.
	    image_bytes (bytes): Decoded image data before writing a new file.
	"""
	workspace: Path
	api_key: str
	client: Optional[ OpenAI ]
	request: Dict[ str, Any ]
	response: Any
	query: str
	model: str
	domains: List[ str ]
	city: str
	country: str
	context_size: str
	store_name: str
	vector_store_id: str
	file_path: Path
	file_id: str
	container_id: str
	max_results: int
	prompt: str
	size: str
	background: str
	tool: Dict[ str, Any ]
	upload: Optional[ BinaryIO ]
	image_bytes: bytes

	def __init__( self, workspace: str = '.' ) -> None:
		"""Initialize hosted state.

		Purpose:
		    Read configuration without constructing a client or contacting a service.

		Args:
		    workspace (str): Root for local file operations; defaults to the current directory.

		Returns:
		    None: Initialize instance members.
		"""
		self.workspace = Path( workspace ).resolve( )
		self.api_key = cfg.OPENAI_API_KEY
		self.client = None
		self.request = { }
		self.response = None
		self.query = ''
		self.model = ''
		self.domains = [ ]
		self.city = ''
		self.country = ''
		self.context_size = 'medium'
		self.store_name = ''
		self.vector_store_id = ''
		self.file_path = self.workspace
		self.file_id = ''
		self.container_id = ''
		self.max_results = 3
		self.prompt = ''
		self.size = '1024x1024'
		self.background = 'auto'
		self.tool = { }
		self.upload = None
		self.image_bytes = b''

	def create_client( self ) -> OpenAI:
		"""Create the SDK client.

		Purpose:
		    Initialize the configured client once with bounded transport timeouts.

		Returns:
		    OpenAI: Reusable OpenAI client.

		Raises:
		    Error: If validation, provider execution, or local file handling fails.
		"""
		try:
			if self.client is None:
				throw_if( 'OPENAI_API_KEY', self.api_key )
				self.client = OpenAI( api_key=self.api_key, timeout=120.0, max_retries=0 )
			return self.client
		except Exception as e:
			exception = Error( e )
			exception.module = 'onboard_tools.hosted'
			exception.cause = 'HostedTools'
			exception.method = 'create_client( self ) -> OpenAI'
			Logger( ).write( exception )
			raise exception from None

	def search_web( self, query: str, model: str, domains: Optional[ List[ str ] ] = None, city: str = '', country: str = '', context_size: str = 'medium' ) -> Dict[ str, Any ]:
		"""Search the web.

		Purpose:
		    Return generated text and complete source/citation records from OpenAI web search.

		Args:
		    query (str): Required nonblank search question.
		    model (str): Required Responses model supporting web search.
		    domains (Optional[List[str]]): Up to 100 domain names; None omits filtering.
		    city (str): Optional approximate city; defaults to an empty string.
		    country (str): Optional uppercase two-letter country code.
		    context_size (str): low, medium, or high; defaults to medium.

		Returns:
		    Dict[str, Any]: text plus the full JSON-compatible response under response.

		Raises:
		    Error: If validation, provider execution, or local file handling fails.
		"""
		try:
			throw_if( 'query', query )
			throw_if( 'model', model )
			if domains is not None and (not isinstance( domains, list ) or len( domains ) > 100):
				raise ValueError( 'domains must be a list containing at most 100 domain names.' )
			self.query = query
			self.model = model
			self.domains = domains if domains is not None else [ ]
			for domain in self.domains:
				if not isinstance( domain, str ) or not re.fullmatch( r'(?:[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?\.)+[A-Za-z]{2,63}', domain ):
					raise ValueError( 'domains must contain domain names without schemes, paths, or ports.' )
			if not isinstance( city, str ) or not isinstance( country, str ):
				raise TypeError( 'city and country must be strings.' )
			if country and not re.fullmatch( r'[A-Z]{2}', country ):
				raise ValueError( 'country must be an uppercase two-letter country code.' )
			if context_size not in ('low', 'medium', 'high'):
				raise ValueError( 'Unsupported context_size.' )
			self.city = city
			self.country = country
			self.context_size = context_size
			self.tool = { 'type': 'web_search', 'search_context_size': self.context_size }
			if self.domains:
				self.tool[ 'filters' ] = { 'allowed_domains': self.domains }
			if self.city or self.country:
				self.tool[ 'user_location' ] = { 'type': 'approximate' }
				if self.city:
					self.tool[ 'user_location' ][ 'city' ] = self.city
				if self.country:
					self.tool[ 'user_location' ][ 'country' ] = self.country
			self.request = { 'model': self.model, 'input': self.query, 'tools': [ self.tool ], 'tool_choice': 'required', 'include': [ 'web_search_call.action.sources' ], 'store': False }
			self.response = self.create_client( ).responses.create( **self.request )
			return { 'text': self.response.output_text, 'response': self.response.model_dump( mode='json' ) }
		except Exception as e:
			exception = Error( e )
			exception.module = 'onboard_tools.hosted'
			exception.cause = 'HostedTools'
			exception.method = "search_web( self, query: str, model: str, domains: Optional[ List[ str ] ] = None, city: str = '', country: str = '', context_size: str = 'medium' ) -> Dict[ str, Any ]"
			Logger( ).write( exception )
			raise exception from None

	def create_store( self, name: str ) -> Dict[ str, Any ]:
		"""Create a file-search store.

		Purpose:
		    Create one named vector store without uploading sample content.

		Args:
		    name (str): Required nonblank vector-store display name.

		Returns:
		    Dict[str, Any]: Created vector-store metadata.

		Raises:
		    Error: If validation, provider execution, or local file handling fails.
		"""
		try:
			throw_if( 'name', name )
			self.store_name = name
			self.response = self.create_client( ).vector_stores.create( name=self.store_name )
			return self.response.model_dump( mode='json' )
		except Exception as e:
			exception = Error( e )
			exception.module = 'onboard_tools.hosted'
			exception.cause = 'HostedTools'
			exception.method = 'create_store( self, name: str ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception from None

	def index_file( self, path: str, vector_store_id: str ) -> Dict[ str, Any ]:
		"""Index an existing local file.

		Purpose:
		    Upload a file within the workspace and attach it to an existing vector store.

		Args:
		    path (str): Required workspace-relative file path.
		    vector_store_id (str): Required existing OpenAI vector-store ID.

		Returns:
		    Dict[str, Any]: file_id, vector_store_id, completed, and index metadata on success.
		        If indexing fails after upload, return completed=False and a safe error message
		        while retaining resource IDs for inspection and retry.

		Raises:
		    Error: If validation, provider execution, or local file handling fails.
		"""
		try:
			throw_if( 'path', path )
			throw_if( 'vector_store_id', vector_store_id )
			self.file_path = (self.workspace / path).resolve( )
			self.vector_store_id = vector_store_id
			if not self.file_path.is_relative_to( self.workspace ) or not self.file_path.is_file( ):
				raise ValueError( 'path must identify a file inside the workspace.' )
			with self.file_path.open( 'rb' ) as self.upload:
				self.response = self.create_client( ).files.create( file=self.upload, purpose='assistants' )
			self.file_id = self.response.id
			try:
				self.response = self.client.vector_stores.files.create_and_poll( vector_store_id=self.vector_store_id, file_id=self.file_id )
				return { 'file_id': self.file_id, 'vector_store_id': self.vector_store_id, 'index': self.response.model_dump( mode='json' ), 'completed': self.response.status == 'completed' }
			except Exception:
				return { 'file_id': self.file_id, 'vector_store_id': self.vector_store_id, 'completed': False, 'error': 'File uploaded; indexing failed or could not be confirmed. Inspect this file ID before retrying.' }
		except Exception as e:
			exception = Error( e )
			exception.module = 'onboard_tools.hosted'
			exception.cause = 'HostedTools'
			exception.method = 'index_file( self, path: str, vector_store_id: str ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception from None

	def search_files( self, query: str, vector_store_id: str, max_results: int = 3 ) -> Dict[ str, Any ]:
		"""Search indexed files.

		Purpose:
		    Retrieve actual matching file chunks without starting a second agent.

		Args:
		    query (str): Required nonblank search text.
		    vector_store_id (str): Required existing vector-store ID.
		    max_results (int): Integer from 1 through 50; defaults to 3.

		Returns:
		    Dict[str, Any]: Search matches, scores, file IDs, and content.

		Raises:
		    Error: If validation, provider execution, or local file handling fails.
		"""
		try:
			throw_if( 'query', query )
			throw_if( 'vector_store_id', vector_store_id )
			if type( max_results ) is not int or not 1 <= max_results <= 50:
				raise ValueError( 'max_results must be an integer from 1 through 50.' )
			self.query = query
			self.vector_store_id = vector_store_id
			self.max_results = max_results
			self.response = self.create_client( ).vector_stores.search( self.vector_store_id, query=self.query, max_num_results=self.max_results )
			return self.response.model_dump( mode='json' )
		except Exception as e:
			exception = Error( e )
			exception.module = 'onboard_tools.hosted'
			exception.cause = 'HostedTools'
			exception.method = 'search_files( self, query: str, vector_store_id: str, max_results: int = 3 ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception from None

	def interpret( self, task: str, model: str ) -> Dict[ str, Any ]:
		"""Run hosted code interpretation.

		Purpose:
		    Execute a task through OpenAI Code Interpreter and retain code, logs, and file citations.

		Args:
		    task (str): Required task for the interpreter.
		    model (str): Required Responses model supporting Code Interpreter.

		Returns:
		    Dict[str, Any]: Generated text and full response including container/file identifiers.

		Raises:
		    Error: If validation, provider execution, or local file handling fails.
		"""
		try:
			throw_if( 'task', task )
			throw_if( 'model', model )
			self.query = task
			self.model = model
			self.tool = { 'type': 'code_interpreter', 'container': { 'type': 'auto' } }
			self.request = { 'model': self.model, 'input': self.query, 'tools': [ self.tool ], 'tool_choice': 'required', 'include': [ 'code_interpreter_call.outputs' ], 'store': False }
			self.response = self.create_client( ).responses.create( **self.request )
			return { 'text': self.response.output_text, 'response': self.response.model_dump( mode='json' ) }
		except Exception as e:
			exception = Error( e )
			exception.module = 'onboard_tools.hosted'
			exception.cause = 'HostedTools'
			exception.method = 'interpret( self, task: str, model: str ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception from None

	def download_file( self, container_id: str, file_id: str, path: str ) -> Dict[ str, Any ]:
		"""Download an interpreter artifact.

		Purpose:
		    Save an explicitly selected container file without replacing an existing local file.

		Args:
		    container_id (str): Required container ID returned by Code Interpreter.
		    file_id (str): Required container file ID.
		    path (str): Required output path within the workspace.

		Returns:
		    Dict[str, Any]: Absolute saved path and byte count.

		Raises:
		    Error: If validation, provider execution, or local file handling fails.
		"""
		try:
			throw_if( 'container_id', container_id )
			throw_if( 'file_id', file_id )
			throw_if( 'path', path )
			self.container_id = container_id
			self.file_id = file_id
			self.file_path = (self.workspace / path).resolve( )
			if not self.file_path.is_relative_to( self.workspace ) or self.file_path.exists( ):
				raise ValueError( 'Choose a new output file inside the workspace.' )
			self.response = self.create_client( ).containers.files.content.retrieve( self.file_id, container_id=self.container_id )
			self.file_path.parent.mkdir( parents=True, exist_ok=True )
			with self.file_path.open( 'xb' ) as output:
				output.write( self.response.content )
			return { 'path': str( self.file_path ), 'bytes': self.file_path.stat( ).st_size }
		except Exception as e:
			exception = Error( e )
			exception.module = 'onboard_tools.hosted'
			exception.cause = 'HostedTools'
			exception.method = 'download_file( self, container_id: str, file_id: str, path: str ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception from None

	def generate_image( self, prompt: str, model: str, path: str, size: str = '1024x1024', background: str = 'auto' ) -> Dict[ str, Any ]:
		"""Generate and save an image.

		Purpose:
		    Use an OpenAI GPT Image model and save one PNG inside the workspace.

		Args:
		    prompt (str): Required image-generation instruction.
		    model (str): Required GPT Image model supporting PNG output.
		    path (str): Required new PNG output path inside the workspace.
		    size (str): auto, 1024x1024, 1536x1024, or 1024x1536.
		    background (str): auto, opaque, or transparent.

		Returns:
		    Dict[str, Any]: Saved path, MIME type, byte count, and model.

		Raises:
		    Error: If validation, provider execution, or local file handling fails.
		"""
		try:
			throw_if( 'prompt', prompt )
			throw_if( 'model', model )
			throw_if( 'path', path )
			if size not in ('auto', '1024x1024', '1536x1024', '1024x1536') or background not in ('auto', 'opaque', 'transparent'):
				raise ValueError( 'Unsupported image size or background.' )
			self.prompt = prompt
			self.model = model
			self.file_path = (self.workspace / path).resolve( )
			self.size = size
			self.background = background
			if not self.file_path.is_relative_to( self.workspace ) or self.file_path.suffix.lower( ) != '.png' or self.file_path.exists( ):
				raise ValueError( 'Choose a new PNG output path inside the workspace.' )
			self.response = self.create_client( ).images.generate( model=self.model, prompt=self.prompt, n=1, size=self.size, background=self.background, output_format='png' )
			if not self.response.data or not self.response.data[ 0 ].b64_json:
				raise ValueError( 'The selected image model did not return PNG base64 data.' )
			self.image_bytes = base64.b64decode( self.response.data[ 0 ].b64_json, validate=True )
			self.file_path.parent.mkdir( parents=True, exist_ok=True )
			with self.file_path.open( 'xb' ) as output:
				output.write( self.image_bytes )
			return { 'path': str( self.file_path ), 'mime_type': 'image/png', 'bytes': self.file_path.stat( ).st_size, 'model': self.model }
		except Exception as e:
			exception = Error( e )
			exception.module = 'onboard_tools.hosted'
			exception.cause = 'HostedTools'
			exception.method = "generate_image( self, prompt: str, model: str, path: str, size: str = '1024x1024', background: str = 'auto' ) -> Dict[ str, Any ]"
			Logger( ).write( exception )
			raise exception from None
