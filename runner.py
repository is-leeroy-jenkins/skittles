"""Command-line execution for the bundled Skittles Agent Skills.

Purpose:
    Resolves an explicitly selected tool through its skill profile, exports
    its function schema, or executes it with JSON arguments using Registry.

Functions:
    main: Parse and execute the selected skill command.

Copyright:
    Copyright (c) 2026 Terry Eppler.

License:
    Permission is hereby granted, free of charge, to any person obtaining a copy of this
    software and associated documentation files to use, copy, modify, merge, publish,
    distribute, sublicense, and/or sell copies of the software, subject to inclusion of
    the copyright notice and permission notice in substantial portions of the software.
    Licensed under the MIT License. See LICENSE.txt.

Contact:
    Terry Eppler, terryeppler@gmail.com or eppler.terry@epa.gov.
"""
from __future__ import annotations

import argparse
import json
import sys

from fonky.boogr import Error, Logger
from fonky.monky import throw_if
from . import SKILL_TOOLS, create_registry


def main( skill: str ) -> int:
	"""Run a skill tool command.

	Purpose:
		Parses the command-line operation and tool selection, obtains an
		independent registry, and prints a JSON schema or result envelope.
		Provider credentials and permissions remain under host control.

	Args:
		skill (str): Nonempty, exact skill identifier supplied by the bundle's entry point.

	Returns:
		int: 0 for successful schema export or execution, 1 for a failed tool
			execution, or 2 for invalid JSON, invalid argument type, or initialization
			failure. Schema and execution results are written to stdout; CLI-generated
			failure messages are written to stderr.

	Raises:
		SystemExit: When argparse handles help (exit 0) or invalid command syntax (exit 2).
	"""
	try:
		# -------- ARGUMENT VALIDATION --------

		throw_if( 'skill', skill, str )
		if skill not in SKILL_TOOLS:
			raise ValueError( 'Unknown skill.' )

		# -------- COMMAND-LINE ARGUMENTS --------

		parser = argparse.ArgumentParser( description=f'Fonky {skill}' )
		commands = parser.add_subparsers( dest='operation', required=True )
		schema = commands.add_parser( 'schema', help='Export a function schema.' )
		schema.add_argument( 'tool', choices=SKILL_TOOLS[ skill ] )
		execute = commands.add_parser( 'execute', help='Execute an approved tool.' )
		execute.add_argument( 'tool', choices=SKILL_TOOLS[ skill ] )
		execute.add_argument( '--arguments', default='{}', help='JSON object of named arguments.' )
		options = parser.parse_args( )

		# -------- TOOL EXECUTION --------

		if options.operation == 'schema':
			registry = create_registry( skill, [ options.tool ] )
			print( json.dumps( registry.to_openai_responses( )[ 0 ], allow_nan=False ) )
			return 0

		arguments = json.loads( options.arguments )
		throw_if( 'arguments', arguments, dict, allow_empty=True )
		registry = create_registry( skill, [ options.tool ] )
		result = registry.execute( name=options.tool, arguments=arguments )
		print( json.dumps( result, allow_nan=False ) )
		return 0 if result[ 'ok' ] else 1
	except Exception as e:
		if not isinstance( e, Error ):
			exception = Error( e )
			exception.module = 'skittles.runner'
			exception.cause = 'main'
			exception.method = 'main( skill: str ) -> int'
			Logger( ).write( exception )
		print( json.dumps( { 'ok': False, 'data': None,
			'error': { 'message': 'Skill command failed. Check arguments and local exception log.' },
			'metadata': { } } ),
			file=sys.stderr )
		return 2
