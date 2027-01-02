"""Offline checks for portable skill bundles and discovery metadata."""

import ast
import inspect
import math
import re
import unittest
from pathlib import Path

import yaml

ROOT = Path( __file__ ).resolve( ).parents[ 1 ]
GUIDES = { path.parent.name: path for path in ( ROOT / 'skills' ).glob( '*/SKILL.md' ) }


class SkillTests( unittest.TestCase ):
    """Check guide metadata, examples, local links and activation prompts."""

    def test_inventory( self ) -> None:
        """Verify that every indexed bundle has its standalone installation files."""
        readme = ( ROOT / 'README.md' ).read_text( encoding='utf-8' )
        self.assertEqual( set( GUIDES ), set( re.findall( r'<a id=([a-z0-9-]+)>', readme ) ) )
        self.assertIn( '<a id="skill-index">', readme )
        for name, guide in GUIDES.items( ):
            with self.subTest( skill=name ):
                text = guide.read_text( encoding='utf-8' )
                self.assertTrue( text.startswith( '---\n' ) )
                metadata = yaml.safe_load( text.split( '---', 2 )[ 1 ] )
                self.assertEqual( name, metadata[ 'name' ] )
                self.assertRegex( name, r'^[a-z0-9]+(?:-[a-z0-9]+)*$' )
                self.assertLessEqual( len( name ), 64 )
                self.assertTrue( 0 < len( metadata[ 'description' ].strip( ) ) <= 1024 )
                self.assertLessEqual( len( metadata.get( 'compatibility', '' ) ), 500 )
                if list( guide.parent.glob( 'scripts/*.py' ) ):
                    for section in ( 'Workflow', 'Example', 'Recovery', 'Constraints' ):
                        self.assertIn( f'## {section}', text )
                    for phrase in ( 'fresh Python process', 'untrusted data', 'Retry-After' ):
                        self.assertIn( phrase, text )
                self.assertTrue( ( guide.parent / 'LICENSE' ).is_file( ), 'LICENSE' )
                scripts = list( ( guide.parent / 'scripts' ).glob( '*.py' ) )
                if scripts:
                    self.assertTrue( ( guide.parent / 'requirements.txt' ).is_file( ), 'requirements.txt' )
                    reference_path = guide.parent / 'references/REFERENCE.md'
                    self.assertTrue( reference_path.is_file( ), 'references/REFERENCE.md' )
                    reference = reference_path.read_text( encoding='utf-8' )
                    for script in scripts:
                        self.assertIn( f'scripts/{script.name}', text )
                        self.assertIn( script.name, reference )
                        compile( script.read_bytes( ), str( script ), 'exec' )

    def test_links( self ) -> None:
        """Resolve Markdown links against their containing file."""
        for path in [ ROOT / 'README.md', *GUIDES.values( ), *( ROOT / 'skills' ).glob( '*/references/REFERENCE.md' ) ]:
            for link in re.findall( r'\]\(([^)]+)\)', path.read_text( encoding='utf-8' ) ):
                if not link.startswith( ( '#', 'https:', 'http:', 'mailto:' ) ):
                    self.assertTrue( ( path.parent / link.split( '#' )[ 0 ] ).exists( ), ( path, link ) )

    def test_examples( self ) -> None:
        """Bind documented calls to source signatures without importing provider SDKs."""
        for name, guide in GUIDES.items( ):
            with self.subTest( skill=name ):
                if not list( guide.parent.glob( 'scripts/*.py' ) ):
                    continue
                examples = re.findall( r'```python\s*(.*?)```', guide.read_text( encoding='utf-8' ), re.DOTALL )
                if not examples:
                    continue
                code = examples[ 0 ]
                example = ast.parse( code )
                imports = [ node for node in example.body if isinstance( node, ast.ImportFrom ) and node.module.startswith( 'scripts.' ) ]
                self.assertTrue( imports )
                for node in imports:
                    file = guide.parent / ( node.module.replace( '.', '/' ) + '.py' )
                    functions = { item.name: item for item in ast.parse( file.read_bytes( ) ).body if isinstance( item, ast.FunctionDef ) }
                    for alias in node.names:
                        args = functions[ alias.name ].args
                        required = len( args.args ) - len( args.defaults )
                        parameters = [ inspect.Parameter( arg.arg, inspect.Parameter.POSITIONAL_OR_KEYWORD,
                            default=inspect.Parameter.empty if index < required else None ) for index, arg in enumerate( args.args ) ]
                        calls = [ item for item in ast.walk( example ) if isinstance( item, ast.Call ) and
                            isinstance( item.func, ast.Name ) and item.func.id == ( alias.asname or alias.name ) ]
                        self.assertTrue( calls )
                        for call in calls:
                            inspect.Signature( parameters ).bind( *call.args, **{ kw.arg: kw.value for kw in call.keywords } )

    def test_activation( self ) -> None:
        """Rank skill descriptions against independent prompts using inverse document frequency."""
        cases = ( ROOT / 'tests/activation.tsv' ).read_text( encoding='utf-8' ).splitlines( )
        prompts = dict( line.split( '\t' ) for line in cases )
        self.assertEqual( set( prompts ), set( GUIDES ) )
        tokens = re.compile( r'[a-z0-9]+' )
        documents = { }
        for name, guide in GUIDES.items( ):
            description = yaml.safe_load( guide.read_text( encoding='utf-8' ).split( '---', 2 )[ 1 ] )[ 'description' ]
            documents[ name ] = set( tokens.findall( ( name + ' ' + description ).lower( ) ) )
        for expected, prompt in prompts.items( ):
            terms = set( tokens.findall( prompt.lower( ) ) )
            weights = { word: math.log( ( len( documents ) + 1 ) / ( 1 + sum( word in doc for doc in documents.values( ) ) ) )
                        for word in terms }
            scores = { name: sum( weights[ term ] for term in terms & doc ) for name, doc in documents.items( ) }
            with self.subTest( prompt=prompt ):
                self.assertGreater( scores.pop( expected ), max( scores.values( ) ), max( scores, key=scores.get ) )
