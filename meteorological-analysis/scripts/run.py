"""Execute the Meteorological Analysis skill through Skittles.

Purpose:
    Provides the fixed-profile command-line entry point for this skill.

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
from skittles.runner import main


if __name__ == '__main__':
	raise SystemExit( main( 'meteorological-analysis' ) )
