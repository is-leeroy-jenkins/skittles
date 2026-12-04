"""Regression coverage for Skittles Agent Skills.

Purpose:
    Verifies skill profile integrity, explicit selection, CLI dispatch, and
    provider mappings without making live provider requests.

Classes:
    SkittlesTests: Regression tests for skill profiles, resources, selection, and dispatch.

Copyright:
    Copyright © 2026 Terry Eppler.

License:
    Permission is hereby granted, free of charge, to any person obtaining a copy of this
    software and associated documentation files to use, copy, modify, merge, publish,
    distribute, sublicense, and/or sell copies of the software, subject to inclusion of
    the copyright notice and permission notice in substantial portions of the software.

Contact:
    Terry Eppler, terryeppler@gmail.com or eppler.terry@epa.gov.
"""
from __future__ import annotations

import ast
import io
import json
import sys
import unittest
from contextlib import redirect_stdout, redirect_stderr
from importlib.resources import files
from unittest.mock import patch

from fonky.boogr import Error, Logger
from fonky.models import ToolDef
from fonky.monky import Catalog, Registry
from skittles import SKILL_TOOLS, create_registry
from skittles.runner import main


class SkittlesTests( unittest.TestCase ):
	"""Verify skill metadata, selection, and execution contracts.

	Purpose:
		Exercises the installed Skittles package, Fonky registry bindings, and CLI
		dispatch using controlled fixtures without live provider requests.

	Attributes:
		No additional instance attributes are declared; each test uses local fixtures.
	"""

	def test_profiles_and_resources( self ) -> None:
		"""Verify each profile matches its bundled skill and catalog entries.

		Purpose:
			Verifies the six installed skill bundles, their ordered tool names, catalog
			entries, provider references, entry-point syntax, and total profile counts.

		Returns:
			None: This method verifies the documented contract through assertions.
		"""
		catalog = Catalog( )
		root = files( 'skittles' )
		expected = { 'legislative-research', 'environmental-analysis',
			'meteorological-analysis', 'geospatial-research',
			'scientific-research', 'demographic-analysis' }
		self.assertEqual( set( SKILL_TOOLS ), expected )
		self.assertEqual( sum( len( names ) for names in SKILL_TOOLS.values( ) ), 46 )
		self.assertEqual( len( { name for names in SKILL_TOOLS.values( ) for name in names } ), 43 )
		for skill, names in SKILL_TOOLS.items( ):
			with self.subTest( skill=skill ):
				self.assertTrue( names )
				self.assertEqual( len( names ), len( set( names ) ) )
				bundle = root.joinpath( skill )
				document = bundle.joinpath( 'SKILL.md' ).read_text( encoding='utf-8' )
				self.assertTrue( document.startswith( f'---\nname: {skill}\n' ) )
				listed = [ line.split( '`' )[ 1 ] for line in document.splitlines( )
					if line.startswith( '- `' ) ]
				self.assertEqual( listed, list( names ) )
				self.assertTrue( bundle.joinpath( 'references', 'providers.md' ).is_file( ) )
				script = bundle.joinpath( 'scripts', 'run.py' ).read_text( encoding='utf-8' )
				ast.parse( script )
				self.assertIn( f"main( '{skill}' )", script )
				for name in names:
					self.assertEqual( catalog.get_entry( name ).name, name )

	def test_provider_bindings( self ) -> None:
		"""Verify every bundled tool resolves to a declared fetcher method.

		Purpose:
			Parses the installed Fonky fetcher source and verifies that each registered
			provider class and method exists.

		Returns:
			None: This method verifies the documented contract through assertions.
		"""
		source = files( 'fonky' ).joinpath( 'fetchers.py' )
		tree = ast.parse( source.read_text( encoding='utf-8-sig' ) )
		classes = { node.name: { member.name for member in node.body
			if isinstance( member, ast.FunctionDef ) } for node in tree.body
			if isinstance( node, ast.ClassDef ) }
		catalog = Catalog( )
		for names in SKILL_TOOLS.values( ):
			for name in names:
				entry = catalog.get_entry( name )
				self.assertIn( entry.provider, classes )
				self.assertIn( entry.method, classes[ entry.provider ] )

	def test_explicit_selection( self ) -> None:
		"""Verify empty, independent, and unauthorized selections.

		Purpose:
			Checks registry isolation, empty selections, invalid skill identifiers, duplicate
			and unauthorized names, invalid argument types, and lazy provider resolution.

		Returns:
			None: This method verifies the documented contract through assertions.
		"""
		with patch( 'fonky.monky.import_module' ) as import_module, patch.object( Logger, 'write' ):
			first = create_registry( 'legislative-research', [ 'congress_get_bill' ] )
			second = create_registry( 'legislative-research', [ ] )
			self.assertEqual( first.names, [ 'congress_get_bill' ] )
			self.assertEqual( second.names, [ ] )
			with self.assertRaises( Error ):
				create_registry( 'unknown', [ ] )
			with self.assertRaises( Error ):
				create_registry( 'legislative-research', [ 'weather_current' ] )
			with self.assertRaises( Error ):
				create_registry( 'legislative-research', [ 'congress_get_bill', 'congress_get_bill' ] )
			with self.assertRaises( Error ):
				create_registry( 'legislative-research', 'congress_get_bill' )
			for invalid in ( None, 42, '', ' ' ):
				with self.subTest( invalid=invalid ), self.assertRaises( Error ):
					create_registry( 'legislative-research', [ invalid ] )
			self.assertFalse( second.execute( 'congress_get_bill', { } )[ 'ok' ] )
			import_module.assert_not_called( )

	def test_registry_dispatch( self ) -> None:
		"""Verify actual Registry execution with a controlled callable.

		Purpose:
			Exercises the existing Registry dispatch and argument binding against an offline
			provider fixture, including successful execution and rejection of missing arguments.

		Returns:
			None: This method verifies the documented contract through assertions.
		"""
		def fetch_bill( congress: int, bill_type: str, bill_number: int ) -> dict:
			"""Return a deterministic provider response.

			Purpose:
				Supplies an offline provider result for registry testing.

			Args:
				congress (int): Congress number supplied by the controlled test.
				bill_type (str): Legislative instrument type supplied by the controlled test.
				bill_number (int): Legislative instrument number supplied by the controlled test.

			Returns:
				dict: Supplied identifiers.
			"""
			return { 'congress': congress, 'bill_type': bill_type, 'bill_number': bill_number }

		tool = ToolDef.from_callable( fetch_bill, name='congress_get_bill', strict=False )
		registry = create_registry( 'legislative-research', [ 'congress_get_bill' ] )
		with patch.object( Catalog, 'get_tool', return_value=tool ), patch.object( Logger, 'write' ):
			result = registry.execute( 'congress_get_bill',
				{ 'congress': 119, 'bill_type': 'hr', 'bill_number': 1 } )
			self.assertTrue( result[ 'ok' ] )
			self.assertEqual( result[ 'data' ][ 'congress' ], 119 )
			self.assertFalse( registry.execute( 'congress_get_bill', { } )[ 'ok' ] )

	def test_cli_dispatch( self ) -> None:
		"""Verify CLI dispatch, error status, and out-of-profile rejection.

		Purpose:
			Checks schema export, execution envelopes, provider failure status, malformed
			JSON, and argparse rejection of tools outside the selected skill.

		Returns:
			None: This method verifies the documented contract through assertions.
		"""
		skill = 'legislative-research'
		tool = 'congress_get_bill'
		arguments = { 'congress': 119, 'bill_type': 'hr', 'bill_number': 1 }
		argv = [ 'run.py', 'execute', tool, '--arguments', json.dumps( arguments ) ]
		envelope = { 'ok': True, 'data': { 'bill': 1 }, 'error': None, 'metadata': { } }
		with patch.object( sys, 'argv', argv ), patch.object( Registry, 'execute',
				return_value=envelope ) as execute, redirect_stdout( io.StringIO( ) ) as output:
			self.assertEqual( main( skill ), 0 )
			self.assertEqual( json.loads( output.getvalue( ) ), envelope )
			execute.assert_called_once_with( name=tool, arguments=arguments )
		with patch.object( sys, 'argv', argv ), patch.object( Registry, 'execute',
				return_value={ 'ok': False, 'data': None } ), redirect_stdout( io.StringIO( ) ):
			self.assertEqual( main( skill ), 1 )
		with patch.object( sys, 'argv', [ 'run.py', 'schema', tool ] ), patch.object(
				Registry, 'to_openai_responses', return_value=[ { 'name': tool } ] ), redirect_stdout(
				io.StringIO( ) ) as output:
			self.assertEqual( main( skill ), 0 )
			self.assertEqual( json.loads( output.getvalue( ) )[ 'name' ], tool )
		with patch.object( sys, 'argv', [ 'run.py', 'execute', tool, '--arguments', '{' ] ), patch.object(
				Logger, 'write' ), redirect_stderr( io.StringIO( ) ):
			self.assertEqual( main( skill ), 2 )
		with patch.object( sys, 'argv', [ 'run.py', 'schema', 'weather_current' ] ), redirect_stderr(
				io.StringIO( ) ), self.assertRaises( SystemExit ) as error:
			main( skill )
		self.assertEqual( error.exception.code, 2 )

	def test_invalid_cli_arguments( self ) -> None:
		"""Reject malformed and non-object JSON before registry construction.

		Purpose:
			Verifies the CLI input contract and error envelope.

		Returns:
			None: Assertions validate the execution boundary.
		"""
		for arguments in ( 'null', '[]', 'true', '123', '"text"', '{' ):
			with (self.subTest( arguments=arguments ),
					patch.object( sys, 'argv', [ 'run.py', 'execute', 'congress_get_bill',
						'--arguments', arguments ] ),
					patch( 'skittles.runner.create_registry' ) as create,
					patch.object( Logger, 'write' ),
					redirect_stderr( io.StringIO( ) ) as output):
				self.assertEqual( main( 'legislative-research' ), 2 )
				create.assert_not_called( )
				self.assertEqual( set( json.loads( output.getvalue( ) ) ),
					{ 'ok', 'data', 'error', 'metadata' } )

	def test_existing_error_preserved( self ) -> None:
		"""Preserve previously wrapped errors without duplicate logging.

		Purpose:
			Verifies that CLI handling does not overwrite originating diagnostics.

		Returns:
			None: Assertions validate the original Error object.
		"""
		error = Error( ValueError( 'Invalid tool' ) )
		error.module = 'monky'
		error.cause = 'Registry'
		error.method = 'select'
		with (patch.object( sys, 'argv', [ 'run.py', 'schema', 'congress_get_bill' ] ),
				patch( 'skittles.runner.create_registry', side_effect=error ),
				patch.object( Logger, 'write' ) as log,
				redirect_stderr( io.StringIO( ) )):
			self.assertEqual( main( 'legislative-research' ), 2 )
			log.assert_not_called( )
			self.assertEqual( ( error.module, error.cause, error.method ),
				( 'monky', 'Registry', 'select' ) )


if __name__ == '__main__':
	unittest.main( )
