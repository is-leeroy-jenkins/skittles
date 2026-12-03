"""Reusable Agent Skills profiles for Skittles.

Purpose:
    Defines the approved tool collections for the bundled skills and constructs
    independent registries for explicitly selected operations.

Functions:
    create_registry: Construct an independent registry for explicitly selected skill tools.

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

from types import MappingProxyType
from typing import List, Mapping

from fonky.boogr import Error, Logger
from fonky.monky import Registry, throw_if


# ---------------- SKILL TOOL PROFILES ----------------

SKILL_TOOLS: Mapping[ str, tuple[ str, ... ] ] = MappingProxyType( {
	'legislative-research': (
		'congress_list_sessions',
		'congress_list_bills',
		'congress_get_bill',
		'congress_list_laws',
		'congress_get_law',
		'congress_list_reports',
		'congress_get_report',
		'govinfo_search',
		'govinfo_get_package',
		'govinfo_list_collection',
	),
	'environmental-analysis': (
		'nasa_get_natural_events',
		'nasa_get_event_categories',
		'nasa_get_fire_hotspots',
		'airnow_current_air_quality',
		'airnow_current_coordinates',
		'epa_get_environmental_data',
		'epa_get_uv_index',
		'openaq_list_countries',
		'openaq_get_latest',
		'usgs_get_monitoring_locations',
		'usgs_get_latest_daily_water',
		'usgs_get_latest_continuous_water',
		'weather_historical',
	),
	'meteorological-analysis': (
		'weather_current',
		'weather_hourly_forecast',
		'weather_daily_forecast',
		'weather_historical',
		'google_weather_current',
		'google_weather_alerts',
	),
	'geospatial-research': (
		'geocode_location',
		'geocode_reverse',
		'geocode_place',
		'usgs_search_earthquakes',
		'usgs_get_monitoring_locations',
		'noaa_get_station',
	),
	'scientific-research': (
		'arxiv_search',
		'wikipedia_search',
		'nasa_get_dataset',
		'nasa_get_fireballs',
		'nasa_get_close_approaches',
		'usgs_search_earthquakes',
		'usgs_get_earthquake_feed',
	),
	'demographic-analysis': (
		'census_get_variables',
		'census_get_data',
		'un_list_datasets',
		'worldpop_list_catalog',
	),
} )


def create_registry( skill: str, names: List[ str ] ) -> Registry:
	"""Create an independent registry for a skill.

	Purpose:
		Restricts the requested operations to the selected skill profile and
		enables only the explicitly supplied names. The trusted host remains
		responsible for authorizing the selection and network access.

	Args:
		skill (str): Nonempty, exact bundled skill directory name.
		names (List[str]): Ordered, unique, nonempty strings naming host-authorized
			tools within the selected profile. An empty list disables all tools.

	Returns:
		Registry: Independent registry containing the requested tools.

	Raises:
		Error: If the skill identifier, collection type, or individual tool name
			is invalid, a tool is unauthorized or duplicated, or registry
			initialization fails.
	"""
	try:
		# -------- ARGUMENT VALIDATION --------

		throw_if( 'skill', skill, str )
		throw_if( 'names', names, list, allow_empty=True )
		if skill not in SKILL_TOOLS:
			raise ValueError( 'Unknown skill.' )
		for name in names:
			throw_if( 'name', name, str )
			if name not in SKILL_TOOLS[ skill ]:
				raise PermissionError( 'Tool is outside the skill profile.' )

		# -------- REGISTRY CONSTRUCTION --------

		registry = Registry( )
		registry.select( names )
		return registry
	except Error:
		raise
	except Exception as e:
		exception = Error( e )
		exception.module = 'skittles'
		exception.cause = 'create_registry'
		exception.method = 'create_registry( skill: str, names: List[ str ] ) -> Registry'
		Logger( ).write( exception )
		raise exception from None
