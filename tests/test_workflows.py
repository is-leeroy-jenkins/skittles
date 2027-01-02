"""Exercise standalone skill entry points with offline provider responses."""

import os
import runpy
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import requests

ROOT = Path( __file__ ).resolve( ).parents[ 1 ]


class WorkflowTests( unittest.TestCase ):
    """Verify provider behavior using fixtures without live credentials."""

    def test_air_quality( self ) -> None:
        """Check credential preflight, AQI processing, empty observations and safe errors."""
        fetch = runpy.run_path( str( ROOT / 'skills/air-now/scripts/fetch_current_zip.py' ) )[ 'fetch_current_zip' ]
        with patch.dict( os.environ, { }, clear=True ), patch( 'requests.get' ) as get:
            with self.assertRaisesRegex( ValueError, 'AIRNOW_API_KEY' ):
                fetch( '20001' )
            get.assert_not_called( )
            os.environ[ 'AIRNOW_API_KEY' ] = 'fixture-secret'
            with self.assertRaises( ValueError ):
                fetch( '123' )
            get.assert_not_called( )
            get.return_value.json.return_value = [ { 'AQI': 15 }, { 'AQI': 61, 'ParameterName': 'O3' } ]
            result = fetch( '20001' )
            self.assertEqual( result[ 'summary' ][ 'max_aqi' ], 61 )
            self.assertEqual( result[ 'summary' ][ 'dominant_parameter' ], 'O3' )
            self.assertNotIn( 'fixture-secret', str( result ) )
            get.return_value.json.return_value = [ ]
            self.assertIsNone( fetch( '20001' )[ 'summary' ][ 'max_aqi' ] )
            response = requests.Response( )
            response.status_code = 403
            response.url = 'https://example.org/?key=fixture-secret'
            get.return_value = response
            with self.assertRaisesRegex( requests.HTTPError, '403' ) as failure:
                fetch( '20001' )
            self.assertNotIn( 'fixture-secret', str( failure.exception ) )
            get.side_effect = requests.Timeout( 'fixture-secret' )
            with self.assertRaises( requests.Timeout ) as timeout:
                fetch( '20001' )
            self.assertNotIn( 'fixture-secret', str( timeout.exception ) )

    def test_uv_city_state( self ) -> None:
        """Check that both UV operations use the caller’s state abbreviation."""
        for period in ( 'daily', 'hourly' ):
            name = f'fetch_{period}_city_state'
            fetch = runpy.run_path( str( ROOT / f'skills/uv-index/scripts/{name}.py' ) )[ name ]
            with patch( 'requests.get' ) as get:
                get.return_value.json.return_value = [ ]
                self.assertEqual( fetch( 'Arlington', 'va' )[ 'rows' ], [ ] )
                self.assertIn( '/STATE/VA/', get.call_args.kwargs[ 'url' ] )

    def test_drive_folder( self ) -> None:
        """Verify folder precedence with a substitute Google Drive retriever."""
        modules = { name: Mock( ) for name in ( 'langchain_core.documents', 'langchain_googledrive.retrievers' ) }
        with patch.dict( sys.modules, modules ), patch.dict( os.environ, { }, clear=True ):
            drive = runpy.run_path( str( ROOT / 'skills/google-drive/scripts/fetch.py' ) )
            retriever = drive[ 'GoogleDriveRetriever' ]
            drive[ 'fetch' ]( 'budget' )
            self.assertEqual( retriever.call_args.kwargs[ 'folder_id' ], 'root' )
            os.environ[ 'GOOGLE_DRIVE_FOLDER_ID' ] = 'selected'
            drive[ 'fetch' ]( 'budget' )
            self.assertEqual( retriever.call_args.kwargs[ 'folder_id' ], 'selected' )
            drive[ 'fetch' ]( 'budget', folder_id='explicit' )
            self.assertEqual( retriever.call_args.kwargs[ 'folder_id' ], 'explicit' )

    def test_crawler( self ) -> None:
        """Follow one permitted link, skip another host and delay between fetches."""
        modules = { name: Mock( ) for name in ( 'bs4', 'playwright.sync_api' ) }
        with patch.dict( sys.modules, modules ), patch( 'requests.get' ) as get, patch( 'time.sleep' ) as delay:
            crawler = runpy.run_path( str( ROOT / 'skills/web-crawler/scripts/crawl.py' ) )
            get.return_value.text = '<a href="/next">Next</a>'
            get.return_value.url = 'https://example.com'
            get.return_value.status_code = 200
            crawler[ 'BeautifulSoup' ].return_value.find_all.return_value = [
                { 'href': 'https://example.org/external' }, { 'href': '/next' } ]
            result = crawler[ 'crawl' ]( 'https://example.com', recursive=True, max_pages=2, include_title=False, include_basic_text=False )
            self.assertEqual( len( result[ 'pages' ] ), 2 )
            self.assertEqual( get.call_args.kwargs[ 'url' ], 'https://example.com/next' )
            delay.assert_called_once_with( 0.25 )

    def test_catalog( self ) -> None:
        """Confirm the National Map catalog accepts an empty query dictionary."""
        fetch = runpy.run_path( str( ROOT / 'skills/national-map/scripts/fetch_datasets.py' ) )[ 'fetch_datasets' ]
        with patch( 'requests.get' ) as get:
            get.return_value.json.return_value = [ ]
            self.assertEqual( fetch( )[ 'rows' ], [ ] )
            self.assertEqual( get.call_args.kwargs[ 'params' ], { } )

    def test_census( self ) -> None:
        """Keep geographic codes and column labels when shaping Census responses."""
        fetch = runpy.run_path( str( ROOT / 'skills/us-census/scripts/fetch_data.py' ) )[ 'fetch_data' ]
        with patch.dict( os.environ, { 'CENSUS_API_KEY': 'fixture-secret' } ), patch( 'requests.get' ) as get:
            get.return_value.json.return_value = [ [ 'NAME', 'state' ], [ 'Alabama', '01' ] ]
            result = fetch( '2023', 'acs/acs5', 'NAME', geography_for='state:*' )
            self.assertEqual( result[ 'data' ][ 'rows' ], [ { 'NAME': 'Alabama', 'state': '01' } ] )
            self.assertNotIn( 'fixture-secret', str( result ) )

    def test_isolation( self ) -> None:
        """Resolve identical import names in fresh processes under different skill roots."""
        for name in ( 'google-search', 'historical-weather' ):
            script = 'from scripts import fetch; print(fetch.__file__)'
            path = subprocess.check_output( [ sys.executable, '-B', '-c', script ], cwd=ROOT / 'skills' / name, text=True, timeout=20 )
            self.assertEqual( Path( path.strip( ) ).resolve( ), ROOT / 'skills' / name / 'scripts/fetch.py' )
